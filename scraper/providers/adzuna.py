"""
Adzuna provider

Official API:
https://developer.adzuna.com/

Supports pagination.
"""
from dotenv import load_dotenv
load_dotenv()

import os
import requests
from datetime import datetime
print("DEBUG ENV:", os.getenv("ADZUNA_APP_ID"), os.getenv("ADZUNA_APP_KEY"))


BASE_URL = "https://api.adzuna.com/v1/api/jobs"
COUNTRY = "us"   # you can change to "in", "gb", etc.


def search(query, limit=1000):
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        print("ERROR: ADZUNA_APP_ID or ADZUNA_APP_KEY not set")
        return []

    results = []
    page = 1
    page_size = 50  # max allowed

    while len(results) < limit:
        url = f"{BASE_URL}/{COUNTRY}/search/{page}"

        params = {
            "app_id": app_id,
            "app_key": app_key,
            "what": query,
            "results_per_page": page_size,
            "content-type": "application/json"
        }

        try:
            r = requests.get(url, params=params, timeout=15)
            r.raise_for_status()
        except Exception as e:
            print("ERROR: Adzuna request failed:", repr(e))
            break

        data = r.json()
        jobs = data.get("results", [])

        if not jobs:
            break

        for job in jobs:
            results.append({
                "id": job.get("id"),
                "position": job.get("title"),
                "company": (job.get("company") or {}).get("display_name"),
                "location": (job.get("location") or {}).get("display_name"),
                "url": job.get("redirect_url"),
                "tags": job.get("category", {}).get("label"),
                "date": _parse_date(job.get("created")),
                "description": job.get("description") or "",
                "remote": "remote" in (job.get("title") or "").lower(),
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
