#!/usr/bin/env python3
"""Precompute village-to-marketplace and village-to-industry road distances."""

import json
import math
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import networkx as nx
from pyproj import Transformer
from shapely.geometry import Point, shape

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from model.config import OSM_USER_AGENT, PROJECT_CRS, SITE_DATA_DIR
from model.phase2_layers import load_district_boundary, transform_geometry


CONFIG_PATH = ROOT / "site" / "config.js"
VILLAGES_PATH = SITE_DATA_DIR / "villages.geojson"
INDUSTRIES_PATH = SITE_DATA_DIR / "industries.geojson"
MARKET_LATEST_PATH = SITE_DATA_DIR / "market" / "latest.json"
MARKET_METADATA_PATH = SITE_DATA_DIR / "market" / "metadata.json"
DISTANCES_PATH = SITE_DATA_DIR / "road_distances.json"
METADATA_PATH = SITE_DATA_DIR / "road_distances_metadata.json"
MAX_DISTANCE_M = 50000
ROAD_BUFFER_M = 50000
ACCESS_SPEED_KPH = 5.0
FALLBACK_SPEED_KPH = 20.0


def load_data_modes(path=CONFIG_PATH):
    source = Path(path).read_text(encoding="utf-8")
    match = re.search(r"DATA_MODE\s*:\s*(\{[^}]*\})", source)
    if not match:
        raise ValueError("site/config.js must define a JSON-compatible DATA_MODE object")
    modes = json.loads(match.group(1))
    for key in ("villages", "industries"):
        if modes.get(key) != "real":
            raise RuntimeError(
                "Refusing to compute road distances from {} data: DATA_MODE.{} must be 'real'."
                .format(modes.get(key, "missing"), key)
            )
    return modes


def load_feature_collection(path):
    with Path(path).open(encoding="utf-8") as file:
        collection = json.load(file)
    if collection.get("type") != "FeatureCollection" or not isinstance(collection.get("features"), list):
        raise ValueError("{} must be a GeoJSON FeatureCollection".format(path))
    return collection


def village_records(collection):
    records = {}
    missing_location = []
    for feature in collection["features"]:
        properties = feature.get("properties") or {}
        code = str(properties.get("lgd_code") or "").strip()
        if not code:
            raise ValueError("A village feature is missing lgd_code")
        if code in records:
            raise ValueError("Duplicate village LGD code: {}".format(code))
        geometry_data = feature.get("geometry")
        point = None
        if geometry_data:
            geometry = shape(geometry_data)
            if geometry.geom_type == "Point":
                point = geometry
            elif geometry.geom_type in ("Polygon", "MultiPolygon"):
                point = geometry.representative_point()
            elif geometry.geom_type == "GeometryCollection" and not geometry.is_empty:
                point = geometry.representative_point()
        if point is None or point.is_empty:
            missing_location.append(code)
        records[code] = {
            "point": point,
            "village_name": properties.get("village_name") or properties.get("name") or "",
        }
    if not records:
        raise ValueError("The village GeoJSON contains no LGD-coded villages")
    if all(record["point"] is None for record in records.values()):
        raise ValueError("No village locations are available; road distances cannot be computed")
    return records, missing_location


def normalize_name(value):
    normalized = unicodedata.normalize("NFKD", str(value or "")).casefold()
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", "", normalized)


def real_mandi_targets(industries, latest_path=MARKET_LATEST_PATH, metadata_path=MARKET_METADATA_PATH):
    if not Path(latest_path).exists() or not Path(metadata_path).exists():
        return [], []
    with Path(metadata_path).open(encoding="utf-8") as file:
        metadata = json.load(file)
    if metadata.get("sample"):
        return [], []
    with Path(latest_path).open(encoding="utf-8") as file:
        latest = json.load(file)
    market_names = sorted({
        str(record.get("market") or "").strip()
        for record in latest
        if str(record.get("market") or "").strip()
    })
    marketplace_index = {}
    for feature in industries["features"]:
        properties = feature.get("properties") or {}
        name = properties.get("name") or properties.get("name:en")
        coordinates = feature.get("geometry", {}).get("coordinates")
        if properties.get("category") != "marketplace" or not name or not coordinates:
            continue
        marketplace_index.setdefault(normalize_name(name), []).append(feature)

    targets = []
    unmatched = []
    for market_name in market_names:
        matches = marketplace_index.get(normalize_name(market_name), [])
        if len(matches) != 1:
            unmatched.append(market_name)
            continue
        feature = matches[0]
        coordinates = feature["geometry"]["coordinates"]
        targets.append({
            "key": "mandi:" + market_name,
            "point": Point(float(coordinates[0]), float(coordinates[1])),
            "kind": "mandi",
        })
    return targets, unmatched


def industry_targets(industries):
    targets = []
    for feature in industries["features"]:
        properties = feature.get("properties") or {}
        osm_id = str(properties.get("osm_id") or "").strip()
        coordinates = feature.get("geometry", {}).get("coordinates")
        if not osm_id or not coordinates or feature.get("geometry", {}).get("type") != "Point":
            continue
        targets.append({
            "key": "buyer:" + osm_id,
            "point": Point(float(coordinates[0]), float(coordinates[1])),
            "kind": "buyer",
        })
    return targets


def buffer_boundary(boundary, distance_m=ROAD_BUFFER_M):
    to_projected = Transformer.from_crs("EPSG:4326", PROJECT_CRS, always_xy=True)
    to_wgs84 = Transformer.from_crs(PROJECT_CRS, "EPSG:4326", always_xy=True)
    projected = transform_geometry(to_projected.transform, boundary)
    return transform_geometry(to_wgs84.transform, projected.buffer(distance_m))


def haversine_m(first, second):
    lon1, lat1 = first
    lon2, lat2 = second
    lat1, lat2 = math.radians(lat1), math.radians(lat2)
    delta_lat = lat2 - lat1
    delta_lon = math.radians(lon2 - lon1)
    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    )
    return 6371008.8 * 2 * math.atan2(math.sqrt(value), math.sqrt(1 - value))


def _edge_travel_seconds(edge):
    if edge.get("travel_time") is not None:
        return float(edge["travel_time"])
    length = float(edge.get("length", 0))
    speed = float(edge.get("speed_kph") or FALLBACK_SPEED_KPH)
    return length / (speed * 1000 / 3600)


def _path_travel_seconds(graph, path):
    seconds = 0.0
    for source, target in zip(path, path[1:]):
        edge_data = graph.get_edge_data(source, target)
        edge = min(edge_data.values(), key=lambda item: float(item.get("length", math.inf)))
        seconds += _edge_travel_seconds(edge)
    return seconds


def _object_span(source, name):
    match = re.search(r"\b{}\s*:\s*".format(re.escape(name)), source)
    if not match:
        raise ValueError("site/config.js is missing {}".format(name))
    start = source.find("{", match.end())
    if start < 0:
        raise ValueError("{} in site/config.js must be an object".format(name))
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(source)):
        character = source[index]
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return start, index + 1
    raise ValueError("{} object in site/config.js is not closed".format(name))


def _replace_js_object(source, name, value):
    start, end = _object_span(source, name)
    serialized = json.dumps(value, ensure_ascii=False, indent=2)
    serialized = "\n".join(
        [serialized.splitlines()[0]]
        + ["  " + line for line in serialized.splitlines()[1:]]
    )
    return source[:start] + serialized + source[end:]


def update_site_config(downloaded_at, config_path=CONFIG_PATH):
    config_path = Path(config_path)
    source = config_path.read_text(encoding="utf-8")
    mode_start, mode_end = _object_span(source, "DATA_MODE")
    modes = json.loads(source[mode_start:mode_end])
    modes["roads"] = "real"
    source = _replace_js_object(source, "DATA_MODE", modes)

    provenance_start, provenance_end = _object_span(source, "DATA_PROVENANCE")
    provenance = json.loads(source[provenance_start:provenance_end])
    provenance["roads"] = {
        "asOf": downloaded_at[:10],
        "source": {
            "en": "OpenStreetMap drive network via OSMnx (ODbL)",
            "hi": "OSMnx से प्राप्त OpenStreetMap सड़क नेटवर्क (ODbL)",
        },
    }
    source = _replace_js_object(source, "DATA_PROVENANCE", provenance)

    files_start, files_end = _object_span(source, "files")
    files_source = source[files_start:files_end]
    for key, value in (
        ("roadDistances", "road_distances.json"),
        ("roadDistanceMetadata", "road_distances_metadata.json"),
    ):
        pattern = r"(\b{}\s*:\s*)null".format(re.escape(key))
        files_source, count = re.subn(
            pattern,
            lambda match: match.group(1) + json.dumps(value),
            files_source,
            count=1,
        )
        if count != 1 and not re.search(r"\b{}\s*:\s*{}".format(re.escape(key), re.escape(json.dumps(value))), files_source):
            raise ValueError("site/config.js files.{} could not be updated".format(key))
    source = source[:files_start] + files_source + source[files_end:]
    config_path.write_text(source, encoding="utf-8")


def compute_distance_matrix(villages, targets, graph, nearest_nodes):
    result = {code: {} for code in villages}
    for code, village in villages.items():
        origin = village["point"]
        if origin is None:
            continue
        origin_node = nearest_nodes(graph, X=origin.x, Y=origin.y)
        origin_node_point = graph.nodes[origin_node]
        origin_snap_m = haversine_m(
            (origin.x, origin.y),
            (float(origin_node_point["x"]), float(origin_node_point["y"])),
        )
        distances, paths = nx.single_source_dijkstra(
            graph,
            origin_node,
            cutoff=MAX_DISTANCE_M,
            weight="length",
        )
        for target in targets:
            destination = target["point"]
            destination_node = nearest_nodes(graph, X=destination.x, Y=destination.y)
            if destination_node not in distances:
                continue
            destination_node_point = graph.nodes[destination_node]
            destination_snap_m = haversine_m(
                (destination.x, destination.y),
                (float(destination_node_point["x"]), float(destination_node_point["y"])),
            )
            total_m = distances[destination_node] + origin_snap_m + destination_snap_m
            if total_m > MAX_DISTANCE_M:
                continue
            connector_seconds = (origin_snap_m + destination_snap_m) / (ACCESS_SPEED_KPH * 1000 / 3600)
            total_seconds = _path_travel_seconds(graph, paths[destination_node]) + connector_seconds
            result[code][target["key"]] = {
                "km": round(total_m / 1000, 1),
                "min": int(round(total_seconds / 60)),
            }
    return result


def download_drive_graph(polygon, osmnx_module=None):
    if osmnx_module is None:
        try:
            import osmnx as osmnx_module
        except ImportError as exc:
            raise RuntimeError(
                "Road download requires OSMnx. Install the updated model/requirements.txt."
            ) from exc
    osmnx_module.settings.use_cache = True
    osmnx_module.settings.log_console = False
    osmnx_module.settings.requests_timeout = 180
    osmnx_module.settings.requests_headers = {"User-Agent": OSM_USER_AGENT}
    graph = osmnx_module.graph_from_polygon(
        polygon,
        network_type="drive",
        simplify=True,
        retain_all=True,
    )
    if not graph.number_of_nodes():
        raise RuntimeError("OpenStreetMap returned an empty drive network")
    graph = osmnx_module.add_edge_speeds(graph)
    return osmnx_module.add_edge_travel_times(graph)


def main():
    modes = load_data_modes()
    if modes.get("industries") != "real":
        raise RuntimeError("Industries must be real OSM data before road distances can be computed")
    village_collection = load_feature_collection(VILLAGES_PATH)
    industry_collection = load_feature_collection(INDUSTRIES_PATH)
    villages, missing_locations = village_records(village_collection)
    targets = industry_targets(industry_collection)
    mandi_targets, unmatched_mandis = real_mandi_targets(industry_collection)
    targets.extend(mandi_targets)
    if not targets:
        raise ValueError("No real buyer, industry, or matched mandi target locations are available")

    boundary = load_district_boundary()
    road_area = buffer_boundary(boundary)
    graph = download_drive_graph(road_area)
    try:
        import osmnx as ox
    except ImportError as exc:
        raise RuntimeError("OSMnx is required for nearest-road-node lookup") from exc
    distances = compute_distance_matrix(
        villages,
        targets,
        graph,
        ox.distance.nearest_nodes,
    )
    DISTANCES_PATH.parent.mkdir(parents=True, exist_ok=True)
    DISTANCES_PATH.write_text(
        json.dumps(distances, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    downloaded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    metadata = {
        "district": "Gumla",
        "source": "OpenStreetMap contributors via OSMnx; ODbL",
        "roads_downloaded_at": downloaded_at,
        "network_type": "drive",
        "road_buffer_km": ROAD_BUFFER_M / 1000,
        "maximum_road_distance_km": MAX_DISTANCE_M / 1000,
        "travel_time": "OSMnx edge speeds; endpoint snap connectors estimated at 5 km/h",
        "village_count": len(villages),
        "villages_without_locations": missing_locations,
        "buyer_or_industry_target_count": sum(target["kind"] == "buyer" for target in targets),
        "matched_mandi_target_count": sum(target["kind"] == "mandi" for target in targets),
        "unmatched_mandi_names": unmatched_mandis,
        "browser_location_sent": False,
    }
    METADATA_PATH.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    update_site_config(downloaded_at)
    print("Wrote road distances for {} villages to {}".format(len(distances), DISTANCES_PATH))
    print("Buyer/industry targets: {}".format(metadata["buyer_or_industry_target_count"]))
    print("Matched mandi targets: {}".format(metadata["matched_mandi_target_count"]))
    print("Villages without a location: {}".format(len(missing_locations)))
    if unmatched_mandis:
        print("Unmatched OSM mandi names: {}".format(", ".join(unmatched_mandis)))


if __name__ == "__main__":
    main()
