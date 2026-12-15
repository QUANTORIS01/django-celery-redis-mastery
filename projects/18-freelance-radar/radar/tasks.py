"""Celery tasks for the Freelance Radar pipeline."""

import logging
import uuid

from celery import chord, shared_task
from django.utils import timezone

from accounts.models import Skill, UserProfile
from .models import Match, RawPost, Source
from .scrapers.registry import get_scraper
from .services import dedup, lock, progress, rate_limit
from .services.matcher import score_post_for_user
from .services.skill_extractor import extract_skills

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Scraping
# ---------------------------------------------------------------------------
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)
def scrape_source(self, source_id: int, run_id: str | None = None) -> dict:
    """Scrape a single Source. Returns a result dict for the chord callback.

    Deduplication strategy: the DB's unique_together (source, external_id)
    constraint is the SOURCE OF TRUTH. We always call get_or_create and only
    skip work when the DB says "already exists". We do NOT short-circuit on a
    Redis "seen" check, because Redis can go out of sync with the DB (e.g.
    after a DB reset) and would silently prevent new rows from ever being
    written. Redis dedup is used for observability only (mark_seen), never
    as a gate.
    """
    source = Source.objects.get(pk=source_id)

    if not lock.acquire(source.slug):
        return {"source_id": source_id, "new_posts": 0, "status": "locked"}

    try:
        if not rate_limit.allow_request(source.slug):
            return {"source_id": source_id, "new_posts": 0, "status": "rate_limited"}

        scraper = get_scraper(source)
        scraped = scraper.fetch()

        new_posts = []
        for sp in scraped:
            post, created = RawPost.objects.get_or_create(
                source=source,
                external_id=sp.external_id,
                defaults={
                    "title": sp.title,
                    "description": sp.description,
                    "url": sp.url,
                    "budget": sp.budget,
                    "posted_at": sp.posted_at,
                    "raw_json": sp.raw or {},
                },
            )
            if created:
                dedup.mark_seen(source.slug, sp.external_id)
                new_posts.append(post)

        source.last_scraped_at = timezone.now()
        source.save(update_fields=["last_scraped_at"])

        for post in new_posts:
            process_raw_post.delay(post.id)

        if run_id:
            progress.increment(run_id, "done")

        return {
            "source_id": source_id,
            "source_slug": source.slug,
            "new_posts": len(new_posts),
            "status": "ok",
        }
    except Exception:
        if run_id:
            progress.increment(run_id, "failed")
        raise
    finally:
        lock.release(source.slug)


@shared_task(bind=True)
def scrape_all_sources(self) -> str:
    """Fan-out: scrape every active source in parallel, then finalize via chord."""
    sources = list(Source.objects.filter(is_active=True))
    if not sources:
        return "No active sources."

    run_id = str(uuid.uuid4())
    progress.start(run_id, len(sources))

    header = [scrape_source.s(src.id, run_id) for src in sources]
    chord(header)(finalize_scrape_run.s(run_id))

    return f"Dispatched {len(sources)} scraping tasks (run_id={run_id})"


@shared_task
def finalize_scrape_run(results: list, run_id: str) -> str:
    """Chord callback: runs after every scrape_source completes."""
    progress.finish(run_id, "finished")
    total_new = sum((r or {}).get("new_posts", 0) for r in results)
    errors = sum(1 for r in results if not isinstance(r, dict))
    logger.info(
        "Scrape run %s finished: %s new posts, %s errors", run_id, total_new, errors
    )
    return f"Run {run_id} finished: {total_new} new posts, {errors} errors"


# ---------------------------------------------------------------------------
# Processing
# ---------------------------------------------------------------------------
@shared_task(bind=True, acks_late=True)
def process_raw_post(self, post_id: int) -> str:
    """Extract skills from the post text and mark it as processed."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning("process_raw_post: post %s no longer exists; skipping.", post_id)
        return f"Post {post_id} not found"

    text = f"{post.title}\n{post.description}"
    skill_slugs = extract_skills(text)
    skill_objs = list(Skill.objects.filter(slug__in=skill_slugs))
    post.skills_required.set(skill_objs)

    post.status = RawPost.Status.PROCESSED
    post.save(update_fields=["status"])

    match_post_for_all_users.delay(post_id)
    return f"Processed post {post_id} with {len(skill_objs)} skills"


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------
@shared_task(bind=True)
def match_post_for_all_users(self, post_id: int) -> str:
    """Score a post against every UserProfile and store Match rows."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning("match_post_for_all_users: post %s no longer exists; skipping.", post_id)
        return f"Post {post_id} not found"

    profiles = UserProfile.objects.select_related("user").prefetch_related("skills")

    new_matches = 0
    for profile in profiles:
        score, reasons = score_post_for_user(post, profile)
        if score < profile.min_score:
            continue
        _, created = Match.objects.update_or_create(
            user=profile.user,
            post=post,
            defaults={"score": score, "reasons": reasons},
        )
        if created:
            new_matches += 1

    return f"Post {post_id} matched {new_matches} new user(s)"


# ---------------------------------------------------------------------------
# DLQ signal helper (called from radar/signals.py)
# ---------------------------------------------------------------------------
def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed-task descriptor to a Redis list (Dead-Letter Queue)."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "radar:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("radar:dlq", 0, 499)  # keep last 500 entries
    except Exception:  # noqa: BLE001
        logger.exception("Failed to push to DLQ")
