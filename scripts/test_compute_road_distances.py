import json
import tempfile
import unittest
from pathlib import Path

import networkx as nx
from shapely.geometry import Point

from scripts import compute_road_distances as roads


class RoadDistanceTests(unittest.TestCase):
    def test_config_is_updated_for_generated_road_data(self):
        source_config = Path(__file__).resolve().parents[1] / "site" / "config.js"
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.js"
            config_path.write_text(source_config.read_text(encoding="utf-8"), encoding="utf-8")
            roads.update_site_config("2026-12-15T12:00:00+00:00", config_path)
            source = config_path.read_text(encoding="utf-8")
            mode_start, mode_end = roads._object_span(source, "DATA_MODE")
            provenance_start, provenance_end = roads._object_span(source, "DATA_PROVENANCE")
            files_start, files_end = roads._object_span(source, "files")
            modes = json.loads(source[mode_start:mode_end])
            provenance = json.loads(source[provenance_start:provenance_end])
            files = source[files_start:files_end]

        self.assertEqual(modes["roads"], "real")
        self.assertEqual(provenance["roads"]["asOf"], "2026-12-15")
        self.assertIn("OpenStreetMap", provenance["roads"]["source"]["en"])
        self.assertIn('roadDistances: "road_distances.json"', files)
        self.assertIn('roadDistanceMetadata: "road_distances_metadata.json"', files)

    def test_refuses_sample_village_inputs(self):
        with self.assertRaisesRegex(RuntimeError, "must be 'real'"):
            roads.load_data_modes()

    def test_computes_road_distance_and_travel_time_for_reachable_target(self):
        graph = nx.MultiDiGraph()
        graph.add_node(1, x=0.0, y=0.0)
        graph.add_node(2, x=0.01, y=0.0)
        graph.add_node(3, x=0.02, y=0.0)
        graph.add_edge(1, 2, length=1000, travel_time=90)
        graph.add_edge(2, 3, length=1000, travel_time=90)
        node_lookup = {(0.0, 0.0): 1, (0.02, 0.0): 3}

        def nearest_nodes(_graph, X, Y):
            return node_lookup[(round(X, 2), round(Y, 2))]

        distances = roads.compute_distance_matrix(
            {"123": {"point": Point(0.0, 0.0)}},
            [{"key": "buyer:w1", "point": Point(0.02, 0.0), "kind": "buyer"}],
            graph,
            nearest_nodes,
        )
        self.assertEqual(distances["123"]["buyer:w1"], {"km": 2.0, "min": 3})

    def test_missing_village_location_keeps_code_with_empty_distances(self):
        graph = nx.MultiDiGraph()
        distances = roads.compute_distance_matrix(
            {"999": {"point": None}},
            [{"key": "buyer:w1", "point": Point(0.02, 0.0), "kind": "buyer"}],
            graph,
            lambda *_args, **_kwargs: None,
        )
        self.assertEqual(distances, {"999": {}})

    def test_sample_market_metadata_never_creates_mandi_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            latest = root / "latest.json"
            metadata = root / "metadata.json"
            latest.write_text(json.dumps([{"market": "Demo"}]), encoding="utf-8")
            metadata.write_text(json.dumps({"sample": True}), encoding="utf-8")
            industries = {
                "features": [{
                    "geometry": {"type": "Point", "coordinates": [84.5, 23.0]},
                    "properties": {"category": "marketplace", "name": "Demo"},
                }]
            }
            targets, unmatched = roads.real_mandi_targets(industries, latest, metadata)
        self.assertEqual(targets, [])
        self.assertEqual(unmatched, [])


if __name__ == "__main__":
    unittest.main()
