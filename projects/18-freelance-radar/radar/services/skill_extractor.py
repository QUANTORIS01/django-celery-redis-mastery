"""Extract skill slugs from free-form text using a keyword map."""

SKILL_KEYWORDS = {
    "python": ["python"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "javascript": ["javascript", " js ", "js,", "js."],
    "react": ["react", "react.js", "reactjs"],
    "vue": ["vue", "vue.js"],
    "node": ["node", "nodejs", "node.js"],
    "css": ["css", "stylesheet"],
    "html": ["html"],
    "postgresql": ["postgres", "postgresql"],
    "mysql": ["mysql"],
    "redis": ["redis"],
    "celery": ["celery"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "linux": ["linux", "ubuntu", "debian"],
    "rest": ["rest", "rest api", "restful"],
    "graphql": ["graphql"],
    "scraping": ["scraping", "scraper", "crawler"],
    "beautifulsoup": ["beautifulsoup", "bs4"],
    "devops": ["devops"],
    "flutter": ["flutter", "dart"],
    "android": ["android", "kotlin"],
    "ios": ["ios", "swift"],
}


def extract_skills(text: str) -> list[str]:
    """Return the list of skill slugs found in the text."""
    if not text:
        return []
    haystack = f" {text.lower()} "
    found: list[str] = []
    for slug, keywords in SKILL_KEYWORDS.items():
        if any(kw in haystack for kw in keywords):
            found.append(slug)
    return found
