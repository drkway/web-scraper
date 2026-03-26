import csv
import json


def save_csv(jobs, path):
    if not jobs:
        open(path, "w").close()
        return
    keys = ["id", "position", "company", "location", "url", "date", "tags", "remote"]
    with open(path, "w", newline='', encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for j in jobs:
            row = {k: j.get(k, "") for k in keys}
            # ensure tags is a string
            if isinstance(row.get("tags"), (list, tuple)):
                row["tags"] = ",".join(row["tags"])
            w.writerow(row)


def save_json(jobs, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
