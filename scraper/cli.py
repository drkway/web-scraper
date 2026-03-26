import argparse
import sys
import re
from scraper.exporter import save_csv, save_json
from scraper.providers import remoteok, remotive,arbeitnow,adzuna


PROVIDERS = {
    "remoteok": remoteok,
    "remotive": remotive,
    "arbeitnow": arbeitnow,
    "adzuna": adzuna
}


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Job-market intelligence scraper")
    p.add_argument("--provider", required=True, choices=PROVIDERS.keys(), help="Provider to query")
    p.add_argument("--query", required=False, default="", help="Search query (keywords)")
    p.add_argument("--limit", type=int, default=50, help="Max results to fetch")
    p.add_argument("--keywords", help="Comma-separated keywords to filter jobs (overrides/augments query)")
    p.add_argument("--category", choices=["cs"], help="Predefined category filters (e.g. 'cs')")
    p.add_argument("--match-mode", choices=["any", "all"], default="any", help="Match any or all keywords")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    provider_module = PROVIDERS[args.provider]
    # If user requests keyword/category filtering, fetch more from provider and filter locally
    keywords = []
    if args.category == "cs":
        keywords.extend([
            "computer science", "computer-science", "cs", "software", "engineer", "developer",
            "programmer", "backend", "frontend", "full-stack", "full stack", "algorithms",
            "data structures", "systems", "devops", "machine learning", "ml", "ai",
            "data engineer", "data scientist",
        ])
    if args.keywords:
        for k in args.keywords.split(","):
            kv = k.strip()
            if kv:
                keywords.append(kv)

    # decide fetch size: when filtering fetch more to have enough matches
    fetch_limit = args.limit
    if keywords:
        fetch_limit = max(args.limit * 5, args.limit)

    jobs = provider_module.search(args.query or "", limit=fetch_limit)

    def _matches(job, kws, mode):
        if not kws:
            return True
        text_parts = [str(job.get("position") or ""), str(job.get("company") or ""),
                      " ".join(job.get("tags") or []), str(job.get("description") or ""), str(job.get("location") or "")]
        text = " ".join(text_parts).lower()
        for kw in kws:
            if not kw:
                continue
            # use word-boundary match where possible
            pattern = r"\b" + re.escape(kw.lower()) + r"\b"
            found = re.search(pattern, text) is not None
            if mode == "any" and found:
                return True
            if mode == "all" and not found:
                return False
        return mode == "all"

    if keywords:
        filtered = [j for j in jobs if _matches(j, keywords, args.match_mode)]
        jobs = filtered[: args.limit]
    # Auto-generate output filenames (timestamped) and write both CSV and JSON
    from datetime import datetime
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    csv_path = f"{args.provider}_jobs_{ts}.csv"
    json_path = f"{args.provider}_jobs_{ts}.json"
    save_csv(jobs, csv_path)
    print(f"Wrote {len(jobs)} jobs to {csv_path}")
    save_json(jobs, json_path)
    print(f"Wrote {len(jobs)} jobs to {json_path}")
    # also save a JSON copy for Playwright consumers when running RemoteOK
    try:
        if args.provider == "remoteok":
            save_json(jobs, "wwr_playwright.json")
            print(f"Also wrote {len(jobs)} jobs to wwr_playwright.json")
    except Exception:
        pass
