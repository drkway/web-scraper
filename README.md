Job-market intelligence scraper

This project fetches job listings from providers and exports them to CSV/JSON.

Quick start

1. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the scraper (example):

```bash
python run_scraper.py --provider remoteok --query "python" --limit 50 --output jobs.csv
```

Files of interest

- run_scraper.py: entrypoint
- scraper/cli.py: CLI orchestrator
- scraper/providers/remoteok.py: RemoteOK provider implementation
- scraper/exporter.py: CSV/JSON exporters

Notes

- RemoteOK is used as an example provider (its public API is used). Replace or extend providers as needed.
