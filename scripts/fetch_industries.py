#!/usr/bin/env python3
"""Fetch OSM marketplaces, agricultural suppliers, and industrial sites for Gumla."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from pyproj import Transformer
from shapely.geometry import Point, mapping

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from model.config import OSM_USER_AGENT, OVERPASS_URL, SITE_DATA_DIR
from model.phase2_layers import load_district_boundary, transform_geometry


OUTPUT_PATH = SITE_DATA_DIR / "industries.geojson"
REQUEST_TIMEOUT = 180
ROAD_TARGET_BUFFER_M = 50000


def build_query(bounds):
    min_lon, min_lat, max_lon, max_lat = bounds
    bbox = "{},{},{},{}".format(min_lat, min_lon, max_lat, max_lon)
    return (
        "[out:json][timeout:120];("
        'nwr["amenity"="marketplace"]({bbox});'
        'nwr["shop"~"^(wholesale|farm|farm_supply|agricultural_supplies|greengrocer)$"]({bbox});'
        'nwr["industrial"]({bbox});'
        'nwr["man_made"="works"]({bbox});'
        'nwr["craft"~"^(mill|food|bakery|brewery)$"]({bbox});'
        ");out center tags;"
    ).format(bbox=bbox)


def classify_tags(tags):
    if tags.get("amenity") == "marketplace":
        return "marketplace", True
    shop = tags.get("shop", "")
    if shop in ("wholesale", "greengrocer"):
        return "produce_buyer", True
    if shop in ("farm", "farm_supply", "agricultural_supplies"):
        return "agricultural_supplier", False
    if tags.get("industrial") in ("food", "grain_mill", "sawmill"):
        return "food_or_agri_processor", True
    if tags.get("craft") in ("mill", "food", "bakery", "brewery"):
        return "food_or_agri_processor", True
    if tags.get("industrial") or tags.get("man_made") == "works":
        return "industrial_site", False
    return None, False


def buffered_search_area(boundary, distance_m=ROAD_TARGET_BUFFER_M):
    to_projected = Transformer.from_crs("EPSG:4326", "EPSG:32645", always_xy=True)
    to_wgs84 = Transformer.from_crs("EPSG:32645", "EPSG:4326", always_xy=True)
    projected = transform_geometry(to_projected.transform, boundary)
    return transform_geometry(to_wgs84.transform, projected.buffer(distance_m))


def elements_to_features(elements, search_area, district_boundary):
    features = []
    seen = set()
    for element in elements:
        osm_type = element.get("type")
        osm_id = element.get("id")
        tags = element.get("tags") or {}
        kind, buyer_candidate = classify_tags(tags)
        if not kind or osm_type not in ("node", "way", "relation") or osm_id is None:
            continue
        point_data = element if osm_type == "node" else element.get("center")
        if not point_data or point_data.get("lat") is None or point_data.get("lon") is None:
            continue
        point = Point(float(point_data["lon"]), float(point_data["lat"]))
        identity = "{}{}".format(osm_type[0], osm_id)
        if identity in seen or not search_area.covers(point):
            continue
        seen.add(identity)
        properties = {
            "osm_id": identity,
            "osm_type": osm_type,
            "name": tags.get("name") or tags.get("name:en") or None,
            "name_hi": tags.get("name:hi") or None,
            "category": kind,
            "buyer_candidate": buyer_candidate,
            "within_gumla": district_boundary.covers(point),
            "tags": tags,
        }
        features.append(
            {"type": "Feature", "geometry": mapping(point), "properties": properties}
        )
    return features


def fetch_industries(boundary, post=requests.post):
    search_area = buffered_search_area(boundary)
    query = build_query(search_area.bounds)
    response = post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": OSM_USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload.get("elements"), list):
        raise ValueError("Overpass response does not contain an elements array")
    return elements_to_features(payload["elements"], search_area, boundary)


def write_industries(features, output_path=OUTPUT_PATH):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    collection = {
        "type": "FeatureCollection",
        "metadata": {
            "district": "Gumla",
            "source": "OpenStreetMap contributors",
            "attribution": "© OpenStreetMap contributors, ODbL",
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "search_extent": "Gumla boundary buffered by 50 km for nearby road-distance targets",
            "feature_count": len(features),
        },
        "features": features,
    }
    output_path.write_text(
        json.dumps(collection, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    return output_path


def main():
    boundary = load_district_boundary()
    try:
        features = fetch_industries(boundary)
    except requests.RequestException as exc:
        raise RuntimeError(
            "OpenStreetMap Overpass download failed; no sample data was substituted. "
            "Retry later or provide an OSM-derived GeoJSON input."
        ) from exc
    output = write_industries(features)
    print("Wrote {} real OSM features to {}".format(len(features), output))
    print("Within Gumla: {}".format(sum(feature["properties"]["within_gumla"] for feature in features)))
    for category in sorted({feature["properties"]["category"] for feature in features}):
        count = sum(feature["properties"]["category"] == category for feature in features)
        print("{}: {}".format(category, count))


if __name__ == "__main__":
    main()
