"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# data/jobs.json next to the package, so load() works from any working directory.
DEFAULT_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")


def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """'bangalore' / 'Bangalore' / ' BANGALORE ' -> 'Bengaluru'; 'PUNE' -> 'Pune'."""
    c = " ".join(city.split())            # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None   # was nums[-1]: "0-2 yrs" -> 2


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def canonical_url(url):
    """Drop tracking params (utm_*, fbclid, gclid...), fragment and trailing slash."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not (k.lower().startswith("utm_") or k.lower() in {"fbclid", "gclid", "ref"})]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(query), ""))


def _key(j):
    # Case-insensitive company + title + normalised city, plus the canonical URL.
    # The URL is part of the key because the data has many *different* posts that
    # share company/title/city (different URL, date and experience); merging those
    # silently dropped real fresher posts.
    return (j["company"].strip().casefold(), " ".join(j["title"].split()).casefold(),
            normalize_city(j["city"]).casefold(), canonical_url(j.get("url")))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link, ignoring case and tracking params)."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def _clean(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]


def fresher_feed(jobs):
    return [j for j in _clean(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, de-duplicated posts filtered by city and title text, newest first.

    city: matched after normalising, so 'bangalore', 'Bengaluru' and 'BENGALURU' all work.
    role_contains: case-insensitive substring of the title.
    fresher_only: keep only posts that accept 0-1 years of experience.
    """
    want_city = normalize_city(city).casefold() if city and city.strip() else None
    needle = " ".join(role_contains.split()).casefold() if role_contains and role_contains.strip() else None
    out = []
    for j in _clean(jobs):
        if fresher_only and not is_fresher(j):
            continue
        if want_city and j["city"].casefold() != want_city:
            continue
        if needle and needle not in " ".join(j["title"].split()).casefold():
            continue
        out.append(j)
    # Newest first (ISO dates sort as strings); ties broken by id for a stable order.
    out.sort(key=lambda j: j.get("id", ""))
    out.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return out
