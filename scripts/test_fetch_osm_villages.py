import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shapely.geometry import box

from scripts.fetch_osm_villages import build_cache, place_features


class VillageCacheTests(unittest.TestCase):
    def test_extracts_named_places_and_skips_duplicates_and_unmatched(self):
        boundary = box(0, 0, 1, 1)
        elements = [
            {
                "type": "node", "id": 10, "lat": 0.4, "lon": 0.5,
                "tags": {
                    "place": "village", "name": "Gaon", "name:hi": "गांव",
                    "name:en": "Village", "block": "Gumla",
                },
            },
            {
                "type": "node", "id": 10, "lat": 0.4, "lon": 0.5,
                "tags": {"place": "village", "name": "Duplicate"},
            },
            {"type": "node", "id": 11, "lat": 0.6, "lon": 0.6, "tags": {"place": "hamlet"}},
            {
                "type": "node", "id": 12, "lat": 1.5, "lon": 1.5,
                "tags": {"place": "town", "name": "Outside"},
            },
        ]

        features, outside_count, unnamed_count = place_features(elements, boundary)

        self.assertEqual(len(features), 1)
        self.assertEqual(features[0]["properties"]["village_name_hi"], "गांव")
        self.assertEqual(features[0]["properties"]["block"], "Gumla")
        self.assertEqual(features[0]["geometry"]["coordinates"], [0.5, 0.4])
        self.assertEqual(outside_count, 1)
        self.assertEqual(unnamed_count, 1)

    def test_cache_writes_real_overpass_features_and_reports_unnamed_places(self):
        elements = [
            {"type": "node", "id": 4, "lat": 0.5, "lon": 0.5, "tags": {"place": "town", "name": "Town"}}
        ]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "villages_osm.json"
            with patch("scripts.fetch_osm_villages.fetch_overpass", return_value=elements), patch(
                "scripts.fetch_osm_villages.fetch_district_boundary", return_value=box(0, 0, 1, 1)
            ):
                cache = build_cache(output_path=output)
            saved = json.loads(output.read_text(encoding="utf-8"))

        self.assertEqual(cache["metadata"]["feature_count"], 1)
        self.assertEqual(cache["metadata"]["unmatched_place_count"], 0)
        self.assertEqual(saved["features"][0]["properties"]["village_name"], "Town")
        self.assertNotIn("sample", json.dumps(saved).lower())


if __name__ == "__main__":
    unittest.main()
