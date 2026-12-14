import unittest

from shapely.geometry import box

from scripts.fetch_industries import build_query, classify_tags, elements_to_features


class IndustryFetchTests(unittest.TestCase):
    def test_classifies_only_explicit_market_and_industry_tags(self):
        self.assertEqual(classify_tags({"amenity": "marketplace"}), ("marketplace", True))
        self.assertEqual(classify_tags({"shop": "wholesale"}), ("produce_buyer", True))
        self.assertEqual(classify_tags({"industrial": "brickyard"}), ("industrial_site", False))
        self.assertEqual(classify_tags({"shop": "clothes"}), (None, False))

    def test_feature_output_is_clipped_to_search_area_and_marks_district_membership(self):
        search_area = box(0, 0, 2, 2)
        district = box(0, 0, 1, 1)
        elements = [
            {"type": "node", "id": 1, "lon": 0.5, "lat": 0.5, "tags": {"amenity": "marketplace"}},
            {"type": "node", "id": 2, "lon": 1.5, "lat": 1.5, "tags": {"industrial": "brickyard"}},
            {"type": "node", "id": 3, "lon": 3, "lat": 3, "tags": {"industrial": "brickyard"}},
        ]
        features = elements_to_features(elements, search_area, district)
        self.assertEqual(len(features), 2)
        self.assertTrue(features[0]["properties"]["within_gumla"])
        self.assertFalse(features[1]["properties"]["within_gumla"])

    def test_overpass_query_uses_the_requested_bbox(self):
        query = build_query((84.0, 22.0, 85.0, 24.0))
        self.assertIn('(22.0,84.0,24.0,85.0)', query)
        self.assertIn('["amenity"="marketplace"]', query)


if __name__ == "__main__":
    unittest.main()
