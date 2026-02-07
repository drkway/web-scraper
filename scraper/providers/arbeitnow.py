"""
Arbeitnow provider

Public API:
https://www.arbeitnow.com/api/job-board-api

Supports real pagination.
"""

import requests
from datetime import datetime

API_URL = "https://www.arbeitnow.com/api/job-board-api"


def search(query, limit=1000):
    results = []
    page = 1
    q = (query or "").lower()

    while len(results) < limit:
        try:
            r = requests.get(API_URL, params={"page": page}, timeout=15)
            r.raise_for_status()
        except Exception as e:
            print("ERROR: Arbeitnow request failed:", repr(e))
            break

        data = r.json()
        jobs = data.get("data", [])

        if not jobs:
            break  # no more pages

        for job in jobs:
            title = (job.get("title") or "").lower()
            company = (job.get("company_name") or "").lower()
            tags = " ".join(job.get("tags") or []).lower()

            if q and q not in title and q not in company and q not in tags:
                continue

            results.append({
                "id": job.get("slug"),
                "position": job.get("title"),
                "company": job.get("company_name"),
                "location": job.get("location"),
                "url": job.get("url"),
                "tags": job.get("tags") or [],
                "date": _parse_date(job.get("created_at")),
                "description": job.get("description") or "",
                "remote": job.get("remote", True),
            })

            if len(results) >= limit:
                break

        page += 1

    return results


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except Exception:
        return None
