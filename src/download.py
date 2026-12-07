"""Download an immutable, provenance-recorded snapshot of OMB expense data."""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent.parent


def request_json(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "NYCFiscalAnalytics/0.1", "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)


def source_state(config, where):
    metadata = request_json(config["metadata_url"])
    rows = request_json(config["resource_url"], {"$select": "count(*) as count", "$where": where})
    if len(rows) != 1 or "count" not in rows[0] or "rowsUpdatedAt" not in metadata:
        raise ValueError("Source did not return its count or data update timestamp")
    return {"count": int(rows[0]["count"]), "data_updated_at": metadata["rowsUpdatedAt"]}


def download(config, output_dir):
    year = int(config["minimum_fiscal_year"])
    page_size = int(config["page_size"])
    if year < 1900 or page_size < 1 or page_size > 50000:
        raise ValueError("Invalid fiscal year or page size")
    where = f"fiscal_year >= {year}"
    output_dir.mkdir(parents=True, exist_ok=True)
    start = source_state(config, where)
    if start["count"] == 0:
        raise ValueError("Source returned zero rows; refusing to publish an empty snapshot")
    retrieved_at = dt.datetime.now(dt.timezone.utc).isoformat()
    with tempfile.TemporaryDirectory(prefix=".download-", dir=output_dir) as tmp:
        temp = Path(tmp)
        digest = hashlib.sha256()
        ids = set()
        total = 0
        with (temp / "rows.jsonl").open("wb") as raw:
            while total < start["count"]:
                params = {"$select": "*, :id", "$where": where, "$order": ":id", "$limit": page_size, "$offset": total}
                page = request_json(config["resource_url"], params)
                if not isinstance(page, list) or not page or len(page) > page_size:
                    raise ValueError(f"Unexpected or empty page at offset {total}")
                for row in page:
                    row_id = row.get(":id")
                    if not row_id or row_id in ids:
                        raise ValueError(f"Missing or repeated source row ID at offset {total}")
                    ids.add(row_id)
                    line = (json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
                    raw.write(line)
                    digest.update(line)
                total += len(page)
                print(f"Downloaded {total:,} / {start['count']:,} rows", flush=True)
        if total != start["count"] or source_state(config, where) != start:
            raise ValueError("Source count or update timestamp changed during download; retry")
        sha = digest.hexdigest()
        manifest = {"dataset_id": config["dataset_id"], "source_url": config["resource_url"], "metadata_url": config["metadata_url"], "retrieved_at_utc": retrieved_at, "filter": where, "ordering": ":id", "row_count": total, "sha256": sha, "source_data_updated_at": start["data_updated_at"], "format": "jsonl", "file": "rows.jsonl"}
        (temp / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        destination = output_dir / sha
        if destination.exists():
            old = destination / "rows.jsonl"
            if not old.is_file() or not (destination / "manifest.json").is_file():
                raise ValueError(f"Existing snapshot is incomplete: {destination}")
            with old.open("rb") as existing:
                existing_sha = hashlib.file_digest(existing, "sha256").hexdigest()
            if existing_sha != sha:
                raise ValueError(f"Existing snapshot is incomplete or corrupt: {destination}")
            print(f"Snapshot already exists: {destination}")
            return destination
        # Rename is atomic on the same filesystem. Refuse to replace an existing snapshot.
        os.rename(temp, destination)
        print(f"Saved snapshot: {destination}")
        return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config/source.json")
    parser.add_argument("--output", type=Path, default=ROOT / "data/raw")
    args = parser.parse_args()
    with args.config.open(encoding="utf-8") as source:
        config = json.load(source)
    download(config, args.output)


if __name__ == "__main__":
    main()
