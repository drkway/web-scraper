"""RemoteOK provider

Uses the public RemoteOK JSON endpoint: https://remoteok.com/api
This returns an array where the first element is metadata; jobs follow.
"""
import requests
from datetime import datetime
from dateutil import parser as dateparser
from urllib.parse import urlparse, urlunparse, urljoin

API_URL = "https://remoteok.com/api"


def _normalize(item):
    raw_url = item.get("url") or item.get("apply_url") or item.get("path") or ""
    # normalize: ensure absolute URL and lowercase host
    if raw_url.startswith("/"):
        raw_url = urljoin("https://remoteok.com", raw_url)
    try:
        p = urlparse(raw_url)
        if p.netloc:
            p = p._replace(netloc=p.netloc.lower())
            normalized_url = urlunparse(p)
        else:
            normalized_url = raw_url
    except Exception:
        normalized_url = raw_url

    return {
        "id": item.get("id") or item.get("slug"),
        "position": item.get("position") or item.get("title"),
        "company": item.get("company"),
        "location": item.get("location") or item.get("tags"),
        "url": normalized_url,
        "tags": item.get("tags") or [],
        "date": _parse_date(item.get("date") or item.get("timestamp")),
        "description": item.get("description") or "",
        "remote": True,
    }


def _parse_date(value):
    if not value:
        return None
    try:
        # RemoteOK sometimes returns ISO strings or timestamps
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value).isoformat()
        return dateparser.parse(value).isoformat()
    except Exception:
        return None


def search(query, limit=1000):
    headers = {"User-Agent": "job-scraper/0.1 (+https://example.com)"}
    try:
        r = requests.get(API_URL, headers=headers, timeout=15)
        r.raise_for_status()
    except Exception:
        return []
    data = r.json()
    if not isinstance(data, list) or len(data) == 0:
        return []
    jobs_raw = data[1:]
    results = []
    q = query.lower()
    for item in jobs_raw:
        title = (item.get("position") or item.get("title") or "").lower()
        company = (item.get("company") or "").lower()
        tags = " ".join(item.get("tags") or []).lower()
        if q in title or q in company or q in tags:
            results.append(_normalize(item))
            if len(results) >= limit:
                break
    return results
