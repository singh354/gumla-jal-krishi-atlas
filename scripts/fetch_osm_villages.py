#!/usr/bin/env python3
"""Build a real OSM place-name cache for Gumla, without substituting sample villages."""

import json
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests
from shapely.geometry import Point, shape

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from model.config import NOMINATIM_URL, OSM_USER_AGENT, OVERPASS_URL, SITE_DATA_DIR


OUTPUT_PATH = SITE_DATA_DIR / "villages_osm.json"
DISTRICT_RELATION_ID = 1972015
OSM_MAP_URL = "https://api.openstreetmap.org/api/0.6/map"
PLACE_VALUES = {"village", "hamlet", "town"}
REQUEST_TIMEOUT = 60
MAX_BBOX_AREA = 0.20
MIN_BBOX_SIZE = 0.025


def build_overpass_query():
    return (
        "[out:json][timeout:60];"
        "relation({});map_to_area->.gumla;"
        "(node(area.gumla)[\"place\"~\"^(village|hamlet|town)$\"];"
        "way(area.gumla)[\"place\"~\"^(village|hamlet|town)$\"];"
        "relation(area.gumla)[\"place\"~\"^(village|hamlet|town)$\"];);"
        "out center tags;"
    ).format(DISTRICT_RELATION_ID)


def fetch_overpass(session=requests):
    response = session.get(
        OVERPASS_URL,
        params={"data": build_overpass_query()},
        headers={"User-Agent": OSM_USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload.get("elements"), list):
        raise ValueError("Overpass response does not contain an elements array")
    return payload["elements"]


def fetch_district_boundary(session=requests):
    response = session.get(
        NOMINATIM_URL,
        params={
            "county": "Gumla",
            "state": "Jharkhand",
            "country": "India",
            "format": "jsonv2",
            "polygon_geojson": 1,
            "limit": 5,
        },
        headers={"User-Agent": OSM_USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    results = response.json()
    for result in results:
        if (
            result.get("osm_type") == "relation"
            and int(result.get("osm_id", 0)) == DISTRICT_RELATION_ID
            and result.get("geojson")
        ):
            boundary = shape(result["geojson"])
            if boundary.is_valid and not boundary.is_empty:
                return boundary
    raise ValueError("Nominatim did not return Gumla relation 1972015 geometry")


def _map_bbox(session, bounds):
    west, south, east, north = bounds
    if (east - west) * (north - south) > MAX_BBOX_AREA:
        raise ValueError("OSM API map request exceeds the supported bounding-box area")
    response = session.get(
        OSM_MAP_URL,
        params={"bbox": "{},{},{},{}".format(west, south, east, north)},
        headers={"User-Agent": OSM_USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return ET.fromstring(response.content)


def fetch_map_nodes(boundary, session=requests, pause_seconds=0.25):
    min_lon, min_lat, max_lon, max_lat = boundary.bounds
    nodes = {}

    def fetch_bounds(west, south, east, north):
        if (east - west) * (north - south) > MAX_BBOX_AREA:
            raise ValueError("OSM API map request exceeds the supported bounding-box area")
        try:
            root = _map_bbox(session, (west, south, east, north))
        except requests.HTTPError as error:
            response = getattr(error, "response", None)
            if (
                response is None
                or response.status_code != 400
                or max(east - west, north - south) <= MIN_BBOX_SIZE
            ):
                raise
            middle_lon = (west + east) / 2
            middle_lat = (south + north) / 2
            for child_bounds in (
                (west, south, middle_lon, middle_lat),
                (middle_lon, south, east, middle_lat),
                (west, middle_lat, middle_lon, north),
                (middle_lon, middle_lat, east, north),
            ):
                fetch_bounds(*child_bounds)
            return
        for node in root.findall("node"):
            nodes[node.get("id")] = node
        time.sleep(pause_seconds)

    step = 0.30
    lat = min_lat
    while lat < max_lat:
        next_lat = min(lat + step, max_lat)
        lon = min_lon
        while lon < max_lon:
            next_lon = min(lon + step, max_lon)
            fetch_bounds(lon, lat, next_lon, next_lat)
            lon = next_lon
        lat = next_lat
    return list(nodes.values())


def _element_tags(element):
    if isinstance(element, ET.Element):
        return {tag.get("k"): tag.get("v") for tag in element.findall("tag")}
    return element.get("tags") or {}


def _element_location(element):
    if isinstance(element, ET.Element):
        if element.tag != "node":
            return None
        lat, lon = element.get("lat"), element.get("lon")
    else:
        location = element if element.get("type") == "node" else element.get("center")
        if not location:
            return None
        lat, lon = location.get("lat"), location.get("lon")
    if lat is None or lon is None:
        return None
    return float(lon), float(lat)


def place_features(elements, boundary):
    features = []
    seen = set()
    outside_count = 0
    unnamed_count = 0
    for element in elements:
        tags = _element_tags(element)
        if tags.get("place") not in PLACE_VALUES:
            continue
        location = _element_location(element)
        if not location:
            continue
        point = Point(location)
        identity = "{}{}".format(
            "node" if isinstance(element, ET.Element) else element.get("type"),
            element.get("id"),
        )
        if identity in seen:
            continue
        if boundary is not None and not boundary.covers(point):
            outside_count += 1
            continue
        seen.add(identity)
        name = tags.get("name") or tags.get("name:en")
        if not name:
            unnamed_count += 1
            continue
        properties = {
            "osm_id": identity,
            "village_name": name,
            "village_name_en": tags.get("name:en") or name,
            "village_name_hi": tags.get("name:hi"),
            "place": tags["place"],
            "block": tags.get("block") or tags.get("addr:block") or tags.get("addr:subdistrict"),
        }
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(location[0], 6), round(location[1], 6)]},
                "properties": properties,
            }
        )
    features.sort(
        key=lambda feature: (
            (feature["properties"]["block"] or "").casefold(),
            feature["properties"]["village_name"].casefold(),
        )
    )
    return features, outside_count, unnamed_count


def build_cache(output_path=OUTPUT_PATH, session=requests):
    boundary = None
    source = "OpenStreetMap Overpass API"
    try:
        elements = fetch_overpass(session=session)
    except (requests.RequestException, ValueError) as error:
        print(
            "Overpass unavailable ({}); trying the OSM map API with small bounding boxes.".format(error),
            file=sys.stderr,
        )
        boundary = fetch_district_boundary(session=session)
        elements = fetch_map_nodes(boundary, session=session)
        source = "OpenStreetMap API map endpoint (Overpass fallback)"
    else:
        boundary = fetch_district_boundary(session=session)

    features, _outside_count, unnamed_count = place_features(elements, boundary)
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cache = {
        "type": "FeatureCollection",
        "metadata": {
            "district": "Gumla",
            "state": "Jharkhand",
            "source": source,
            "attribution": "© OpenStreetMap contributors, ODbL",
            "boundary_relation": DISTRICT_RELATION_ID,
            "retrieved_at": retrieved_at,
            "feature_count": len(features),
            "unmatched_place_count": unnamed_count,
            "block_field": "OSM tags only; blank where no block tag is mapped",
        },
        "features": features,
    }
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(cache, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    return cache


def main():
    cache = build_cache()
    print("Gumla OSM place features found: {}".format(cache["metadata"]["feature_count"]))
    print("Unmatched/unnamed place features skipped: {}".format(cache["metadata"]["unmatched_place_count"]))
    print("Source: {}".format(cache["metadata"]["source"]))
    print("Wrote {}".format(OUTPUT_PATH))


if __name__ == "__main__":
    main()
