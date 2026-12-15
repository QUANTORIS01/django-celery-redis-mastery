"""Score a post against a user profile."""

from accounts.models import UserProfile


def score_post_for_user(post, profile: UserProfile) -> tuple[int, dict]:
    """Return (score 0-100, reasons dict) for a (post, profile) pair."""
    user_skills = set(profile.skills.values_list("slug", flat=True))
    if not user_skills:
        return 0, {"matched": [], "missing": [], "reason": "no user skills"}

    post_skills = set(post.skills_required.values_list("slug", flat=True))
    if not post_skills:
        return 0, {"matched": [], "missing": [], "reason": "post has no skills"}

    matched = user_skills & post_skills
    missing = post_skills - user_skills

    coverage = len(matched) / len(post_skills)   # how much of post's needs the user covers
    relevance = len(matched) / len(user_skills)  # how much of user's skills are used

    score = int(round((0.7 * coverage + 0.3 * relevance) * 100))

    return score, {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "coverage": round(coverage, 2),
        "relevance": round(relevance, 2),
    }
