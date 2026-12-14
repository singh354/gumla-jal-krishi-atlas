import tempfile
import unittest
from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio.transform import from_origin, xy
from shapely.geometry import Point, box

import model.phase2_layers as phase2
from model.config import PHASE1_EXPORTS, PHASE2_EXPORTS


class Phase2LayerTests(unittest.TestCase):
    def test_crop_suitability_is_weighted_and_bounded(self):
        rules = [
            row for row in phase2.load_crop_rules()
            if row["crop_id"] == "paddy" and row["season"] == "kharif"
        ]
        ideal = {
            "soil_texture_class": 1,
            "ph": 6.2,
            "slope_deg": 1,
            "hand_m": 2,
            "water_distance_m": 100,
            "groundwater_class": 3,
            "rainfall_mm": 1300,
        }
        self.assertEqual(phase2.score_crops(ideal, rules)["kharif"]["paddy"], 100.0)
        outside = dict(ideal, soil_texture_class=12, ph=12, slope_deg=40, hand_m=900,
                       water_distance_m=9000, groundwater_class=1,
                       rainfall_mm=4000)
        self.assertEqual(phase2.score_crops(outside, rules)["kharif"]["paddy"], 0.0)

    def test_village_matching_does_not_invent_unmatched_locations(self):
        rows = [
            {"village_name": "Alpha", "village_name_hi": "", "block": "Block 1", "lgd_code": "101"},
            {"village_name": "Missing", "village_name_hi": "", "block": "Block 2", "lgd_code": "102"},
        ]
        osm = [{
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [84.54, 23.04]},
            "properties": {"name": "Alpha", "source": "OSM"},
        }]
        features, matched, unmatched = phase2.match_village_rows(rows, osm)
        self.assertEqual(matched, 1)
        self.assertEqual(features[0]["geometry"]["type"], "Point")
        self.assertIsNone(features[1]["geometry"])
        self.assertEqual(unmatched[0][0], "Missing")

    def _arrays(self, height=100, width=100):
        arrays = {
            PHASE1_EXPORTS["crop_class"]: np.full((height, width), 3, dtype=np.float32),
            PHASE1_EXPORTS["perennial_water"]: np.zeros((height, width), dtype=np.float32),
            PHASE1_EXPORTS["groundwater_class"]: np.full((height, width), 2, dtype=np.float32),
            PHASE1_EXPORTS["structure_suitability"]: np.zeros((height, width), dtype=np.float32),
        }
        arrays[PHASE1_EXPORTS["crop_class"]][10:35, 10:35] = 1
        arrays[PHASE1_EXPORTS["crop_class"]][35:45, 10:20] = 2
        arrays[PHASE1_EXPORTS["perennial_water"]][15:18, 30:33] = 1
        arrays[PHASE1_EXPORTS["structure_suitability"]][20:23, 20:23] = 3
        arrays[PHASE1_EXPORTS["structure_suitability"]][25:28, 25:28] = 4
        values = {
            "elevation": np.repeat((500 - np.arange(height) * 2)[:, None], width, axis=1),
            "slope": np.full((height, width), 2, dtype=np.float32),
            "hand": np.full((height, width), 20, dtype=np.float32),
            "upstream_area": np.full((height, width), 3.5, dtype=np.float32),
            "soil_texture": np.full((height, width), 7, dtype=np.float32),
            "clay_pct": np.full((height, width), 24, dtype=np.float32),
            "sand_pct": np.full((height, width), 42, dtype=np.float32),
            "organic_carbon": np.full((height, width), 9, dtype=np.float32),
            "ph": np.full((height, width), 6.2, dtype=np.float32),
            "rainfall_kharif": np.full((height, width), 1200, dtype=np.float32),
            "rainfall_rabi": np.full((height, width), 220, dtype=np.float32),
            "rainfall_annual": np.full((height, width), 1450, dtype=np.float32),
            "worldcover": np.full((height, width), 40, dtype=np.float32),
        }
        arrays.update({
            PHASE2_EXPORTS[key]: value for key, value in values.items()
        })
        return arrays

    def test_hex_aggregation_and_astar_route_from_synthetic_arrays(self):
        resolution = phase2.ANALYSIS_RESOLUTION_M
        to_projected = Transformer.from_crs("EPSG:4326", phase2.PROJECT_CRS, always_xy=True)
        base_x, base_y = to_projected.transform(84.54, 23.04)
        left, top = base_x - 4500, base_y + 4500
        transform = from_origin(left, top, resolution, resolution)
        arrays = self._arrays()
        arrays[PHASE1_EXPORTS["crop_class"]][44:48, 50:54] = 1
        boundary = box(left, top - 9000, left + 9000, top)
        boundary_mask = np.ones((100, 100), dtype=bool)
        source_x, source_y = xy(transform, 25, 51, offset="center")
        candidates = [(Point(source_x, source_y), {"type": "check_dam"})]

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            phase2.HEX_OUTPUT = root / "hex_summary.geojson"
            phase2.ROUTE_OUTPUT = root / "routes.geojson"
            phase2.ROUTE_REPORT = root / "unroutable.csv"
            phase2.REPORT_DIR = root
            hexes = phase2.build_hex_summary(
                arrays, transform, 100, 100, boundary, boundary_mask,
                candidates, phase2.load_crop_rules(),
            )
            routes, unmatched = phase2.build_routes(
                arrays, transform, boundary_mask, candidates
            )
            self.assertTrue(hexes)
            self.assertTrue(any("paddy" in item["properties"]["suitability"].get("kharif", {}) for item in hexes))
            self.assertEqual(len(routes), 1)
            self.assertEqual(routes[0]["properties"]["route_type"], "gravity canal")
            self.assertGreater(routes[0]["properties"]["fallow_ha_served"], 0)
            self.assertFalse(unmatched)


if __name__ == "__main__":
    unittest.main()
