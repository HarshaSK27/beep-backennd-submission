"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

TRACKING_PARAMS = {"ref", "fbclid", "gclid"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city spelling and aliases without depending on input case."""
    if not isinstance(city, str):
        return city
    cleaned = " ".join(city.strip().split())
    if not cleaned:
        return cleaned
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = str(experience).lower()
    if not e.strip():
        return None
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    if not nums:
        return None
    return int(nums[0]) if nums[0].isdigit() else float(nums[0])


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Return URL without tracking query parameters for duplicate matching."""
    if not isinstance(url, str) or not url.strip():
        return ""
    parts = urlsplit(url.strip())
    kept_query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS
    ]
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/") or "/",
        urlencode(kept_query),
        "",
    ))


def dedupe(jobs):
    """Remove duplicate posts by case-insensitive company/title/city or canonical URL."""
    seen_keys, seen_urls, out = set(), set(), []
    for job in jobs:
        norm_city = normalize_city(job.get("city", ""))
        key = (
            " ".join(str(job.get("company", "")).split()).casefold(),
            " ".join(str(job.get("title", "")).split()).casefold(),
            " ".join(str(norm_city).split()).casefold(),
        )
        canon_url = _canonical_url(job.get("url", ""))
        if key in seen_keys or (canon_url and canon_url in seen_urls):
            continue
        seen_keys.add(key)
        if canon_url:
            seen_urls.add(canon_url)
        out.append(job)
    return out


def fresher_feed(jobs):
    """Return unique fresher jobs with normalized city names."""
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title text, returning newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
    ]

    wanted_city = normalize_city(city).casefold() if isinstance(city, str) else ""
    if wanted_city:
        results = [
            job for job in results
            if normalize_city(job.get("city", "")).casefold() == wanted_city
        ]

    query = str(role_contains).strip().casefold() if role_contains is not None else ""
    if query:
        results = [
            job for job in results
            if query in str(job.get("title", "")).casefold()
        ]

    return sorted(
        results,
        key=lambda job: str(job.get("posted_on", "")),
        reverse=True,
    )
