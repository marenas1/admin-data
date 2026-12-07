import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.download import download


CONFIG = {"dataset_id": "test", "resource_url": "https://example.test/data", "metadata_url": "https://example.test/meta", "minimum_fiscal_year": 2022, "page_size": 1}
ROWS = [{":id": "a", "agency_number": "001"}, {":id": "b", "agency_number": "002"}]


class SnapshotTests(unittest.TestCase):
    def fetch(self, url, params=None):
        if url.endswith("meta"):
            return {"rowsUpdatedAt": 1}
        if params.get("$select") == "count(*) as count":
            return [{"count": "2"}]
        return ROWS[params["$offset"]:params["$offset"] + params["$limit"]]

    def test_paginated_snapshot_and_repeat(self):
        with tempfile.TemporaryDirectory() as directory, patch("src.download.request_json", self.fetch):
            path = download(CONFIG, Path(directory))
            self.assertEqual(len((path / "rows.jsonl").read_text().splitlines()), 2)
            self.assertEqual(json.loads((path / "manifest.json").read_text())["row_count"], 2)
            before = (path / "manifest.json").read_bytes()
            self.assertEqual(download(CONFIG, Path(directory)), path)
            self.assertEqual((path / "manifest.json").read_bytes(), before)

    def test_duplicate_ids_abort_without_snapshot(self):
        def duplicate(url, params=None):
            result = self.fetch(url, params)
            if params and params.get("$offset") == 1:
                return [ROWS[0]]
            return result
        with tempfile.TemporaryDirectory() as directory, patch("src.download.request_json", duplicate):
            with self.assertRaisesRegex(ValueError, "repeated"):
                download(CONFIG, Path(directory))
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_source_change_aborts(self):
        states = iter([{ "count": 2, "data_updated_at": 1}, {"count": 2, "data_updated_at": 2}])
        with tempfile.TemporaryDirectory() as directory, patch("src.download.request_json", self.fetch), patch("src.download.source_state", side_effect=lambda *_: next(states)):
            with self.assertRaisesRegex(ValueError, "changed"):
                download(CONFIG, Path(directory))
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
