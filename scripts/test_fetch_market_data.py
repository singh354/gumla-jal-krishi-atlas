import json
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from scripts import fetch_market_data as market


class MarketDataTests(unittest.TestCase):
    def test_api_record_normalizes_prices_and_dates(self):
        record = market.normalize_api_record({
            "Commodity": " Paddy ",
            "Variety": "Common",
            "Market": "Gumla",
            "District": "Gumla",
            "State": "Jharkhand",
            "Arrival_Date": "15/10/2025",
            "Min_Price": "2,000",
            "Max_Price": "2300",
            "Modal_Price": "2150.5",
        })
        self.assertEqual(record["date"], "2025-10-15")
        self.assertEqual(record["min_price"], 2000)
        self.assertEqual(record["modal_price"], 2150.5)

    def test_history_deduplicates_and_latest_is_per_commodity_and_market(self):
        older = dict(market.SAMPLE_RECORDS[0])
        newer = dict(older, date="2025-10-15", modal_price=2200)
        merged = market.merge_records([older], [older, newer])
        self.assertEqual(len(merged), 2)
        latest = market.latest_records(merged)
        self.assertEqual(len(latest), 1)
        self.assertEqual(latest[0]["date"], "2025-10-15")

    def test_missing_key_writes_sample_files_with_separate_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prices = root / "prices.json"
            latest = root / "latest.json"
            metadata = root / "metadata.json"
            saved = market.update_market_files([], True, prices, latest, metadata)
            self.assertEqual(len(saved), len(market.SAMPLE_RECORDS))
            self.assertTrue(json.loads(metadata.read_text(encoding="utf-8"))["sample"])
            self.assertTrue(all("sample" not in record for record in saved))
            self.assertTrue(all(isinstance(record["modal_price"], (int, float)) for record in saved))
            self.assertTrue(all(record["date"] for record in json.loads(latest.read_text(encoding="utf-8"))))

    def test_real_history_replaces_sample_without_losing_real_days(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prices = root / "prices.json"
            latest = root / "latest.json"
            metadata = root / "metadata.json"
            market.update_market_files([], True, prices, latest, metadata)
            real = dict(market.SAMPLE_RECORDS[0], date="2026-01-02", modal_price=2400)
            saved = market.update_market_files([real], False, prices, latest, metadata)
            self.assertEqual(saved, [real])
            self.assertFalse(json.loads(metadata.read_text(encoding="utf-8"))["sample"])

    def test_market_areas_are_read_from_site_config(self):
        areas = market.load_market_areas()
        self.assertIn({"state": "Jharkhand", "district": "Gumla"}, areas)
        self.assertIn({"state": "Odisha", "district": "Sundargarh"}, areas)

    def test_api_request_filters_configured_district(self):
        requests = []

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return b'{"records":[],"total":0}'

        def fake_open(request, timeout):
            requests.append((request, timeout))
            return FakeResponse()

        result = market.fetch_district_records(
            "private-test-key",
            [{"state": "Jharkhand", "district": "Gumla"}],
            opener=fake_open,
        )
        self.assertEqual(result, [])
        query = parse_qs(urlparse(requests[0][0].full_url).query)
        self.assertEqual(query["filters[District]"], ["Gumla"])
        self.assertEqual(query["filters[State]"], ["Jharkhand"])
        self.assertEqual(query["api-key"], ["private-test-key"])


if __name__ == "__main__":
    unittest.main()
