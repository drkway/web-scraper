"""
Remotive provider

Uses public Remotive API:
https://remotive.com/api/remote-jobs
"""

import requests
from datetime import datetime

API_URL = "https://remotive.com/api/remote-jobs"


def search(query, limit=1000):
    params = {}
    if query:
        params["search"] = query

    try:
        r = requests.get(API_URL, params=params, timeout=15)
        r.raise_for_status()
    except Exception as e:
        print("ERROR: Remotive request failed:", repr(e))
        return []

    jobs = r.json().get("jobs", [])
    results = []

    for job in jobs[:limit]:
        results.append({
            "id": job.get("id"),
            "position": job.get("title"),
            "company": job.get("company_name"),
            "location": job.get("candidate_required_location"),
            "url": job.get("url"),
            "tags": job.get("tags", []),
            "date": _parse_date(job.get("publication_date")),
            "description": job.get("description") or "",
            "remote": True,
        })

    return results



def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except Exception:
        return None
