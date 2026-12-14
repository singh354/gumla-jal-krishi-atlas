#!/usr/bin/env python3
"""Prepare Phase 2 village, soil, crop-suitability, route and hex data.

The Phase 1 notebook was not available in the workspace. This standalone
module uses only the Phase 1 exports and class meanings explicitly supplied
in the project brief; it does not recreate the unseen crop classifier.
"""

import argparse
import csv
import json
import math
import re
import unicodedata
from pathlib import Path

import networkx as nx
import numpy as np
import rasterio
import requests
from pyproj import Transformer
from shapely import transform as shapely_transform
from rasterio.enums import Resampling
from rasterio.features import geometry_mask, rasterize
from rasterio.transform import Affine, from_origin, xy
from rasterio.warp import reproject, transform_bounds
from scipy import ndimage
from shapely.geometry import LineString, Point, Polygon, shape, mapping
from shapely.ops import unary_union

from model.config import (
    ANALYSIS_RESOLUTION_M,
    CENTER_LATLON,
    CLIMATOLOGY_END,
    CLIMATOLOGY_START,
    CROP_RULES_CSV,
    DISTRICT_BOUNDARY,
    DISTRICT_NAME,
    EE_EXPORT_FOLDER,
    HEX_EDGE_M,
    HEX_OUTPUT,
    MAX_HEX_GEOJSON_BYTES,
    MAX_ROUTE_TO_FALLOW_M,
    NOMINATIM_URL,
    OSM_USER_AGENT,
    OVERPASS_URL,
    PHASE1_EXPORTS,
    PHASE2_EXPORTS,
    PROJECT_CRS,
    RAW_DIR,
    REPORT_DIR,
    ROUTE_LANDCOVER_FACTORS,
    ROUTE_MAX_DETOUR_M,
    ROUTE_OUTPUT,
    ROUTE_REPORT,
    ROUTE_UPHILL_COST_PER_M,
    SITE_DATA_DIR,
    STATE_NAME,
    TEXTURE_NAMES,
    VILLAGE_BOUNDARIES,
    VILLAGE_DIRECTORY_CSV,
    VILLAGE_MATCH_REPORT,
    VILLAGE_OUTPUT,
    WORLD_COVER_BARRIERS,
)
from model.layers import build_earth_engine_images


GEE_EXPORT_SCALE_M = {
    "elevation": 30,
    "slope": 30,
    "hand": 92,
    "upstream_area": 92,
    "worldcover": 10,
    "soil_texture": 250,
    "clay_pct": 250,
    "sand_pct": 250,
    "organic_carbon": 250,
    "ph": 250,
    "rainfall_kharif": 5566,
    "rainfall_rabi": 5566,
    "rainfall_annual": 5566,
}

NUMERIC_RULE_FEATURES = {
    "ph",
    "slope_deg",
    "hand_m",
    "water_distance_m",
    "rainfall_mm",
}


def transform_geometry(transformer, geometry):
    def apply_transform(coordinates):
        x, y = transformer(coordinates[:, 0], coordinates[:, 1])
        if coordinates.shape[1] > 2:
            return np.column_stack((x, y, coordinates[:, 2]))
        return np.column_stack((x, y))

    return shapely_transform(geometry, apply_transform)


def normalize_name(value):
    value = unicodedata.normalize("NFKD", str(value or "")).casefold()
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = re.sub(r"\b(village|gram|gaon)\b", " ", value)
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", "", value)


def parse_geojson_crs(collection, fallback="EPSG:4326"):
    crs = collection.get("crs")
    if isinstance(crs, dict):
        name = (crs.get("properties") or {}).get("name")
        if name:
            return name
    return fallback


def load_geojson(path):
    with Path(path).open(encoding="utf-8") as file:
        collection = json.load(file)
    if collection.get("type") != "FeatureCollection":
        raise ValueError("{} must be a GeoJSON FeatureCollection".format(path))
    return collection


def write_geojson(path, features, metadata=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    collection = {"type": "FeatureCollection", "features": features}
    if metadata:
        collection["metadata"] = metadata
    path.write_text(
        json.dumps(collection, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    return path.stat().st_size


def _round_geojson_coordinates(value):
    if isinstance(value, (list, tuple)):
        if value and isinstance(value[0], (int, float)):
            return [round(float(item), 5) if isinstance(item, (int, float)) else item for item in value]
        return [_round_geojson_coordinates(item) for item in value]
    return value


def _download_district_boundary():
    api_url = "https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/"
    response = requests.get(api_url, timeout=30)
    response.raise_for_status()
    metadata = response.json()
    geojson_url = metadata.get("gjDownloadURL")
    if not geojson_url:
        raise RuntimeError("geoBoundaries did not return its district GeoJSON URL")
    response = requests.get(geojson_url, timeout=90)
    response.raise_for_status()
    collection = response.json()
    matches = []
    for feature in collection.get("features", []):
        properties = feature.get("properties") or {}
        if any(normalize_name(value) == normalize_name(DISTRICT_NAME) for value in properties.values()):
            matches.append(feature)
    if len(matches) != 1:
        raise RuntimeError(
            "Expected one Gumla ADM2 boundary in geoBoundaries, found {}. "
            "Download the India ADM2 GeoJSON from {} and save only Gumla as {}.".format(
                len(matches), api_url, DISTRICT_BOUNDARY
            )
        )
    DISTRICT_BOUNDARY.parent.mkdir(parents=True, exist_ok=True)
    write_geojson(
        DISTRICT_BOUNDARY,
        matches,
        metadata={
            "source": "geoBoundaries gbOpen India ADM2",
            "source_url": api_url,
            "license": metadata.get("boundaryLicense", "ODbL"),
        },
    )
    return matches[0]


def load_district_boundary():
    if DISTRICT_BOUNDARY.exists():
        collection = load_geojson(DISTRICT_BOUNDARY)
        geometries = [shape(feature["geometry"]) for feature in collection["features"] if feature.get("geometry")]
        if not geometries:
            raise ValueError("{} contains no district geometry".format(DISTRICT_BOUNDARY))
        return unary_union(geometries)

    try:
        feature = _download_district_boundary()
    except requests.RequestException as exc:
        raise RuntimeError(
            "Could not download Gumla district boundary automatically. Download the "
            "geoBoundaries India ADM2 GeoJSON from "
            "https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/, extract the "
            "Gumla feature, and save it as {}.".format(DISTRICT_BOUNDARY)
        ) from exc
    return shape(feature["geometry"])


def _header_key(value):
    return re.sub(r"[^a-z0-9]+", "", str(value or "").casefold())


def read_lgd_villages(path=VILLAGE_DIRECTORY_CSV):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            "Village list required. On https://lgdirectory.gov.in/ open "
            "'LGD Codes of Villages', use Search by Hierarchy to select "
            "Jharkhand > Gumla, export/download the village list as CSV, and save it "
            "as {}. Keep the LGD village code, village name and development-block "
            "columns.".format(path)
        )
    aliases = {
        "village_name": {"villagename", "villagenameenglish", "villagenameinenglish", "village"},
        "village_name_hi": {"villagenamehi", "villagenameinhindi", "villagenamehindi"},
        "block": {"block", "blockname", "developmentblock", "developmentblockname", "developmentblockenglish"},
        "lgd_code": {"lgdcode", "villagecode", "villagelgdcode", "villagelocalgovernmentdirectorycode"},
    }
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        keys = {_header_key(header): header for header in (reader.fieldnames or [])}
        columns = {}
        for field, names in aliases.items():
            columns[field] = next((keys[name] for name in names if name in keys), None)
        if not columns["village_name"] or not columns["lgd_code"] or not columns["block"]:
            raise ValueError(
                "{} needs village name, LGD village code, and development block columns.".format(path)
            )
        for source in reader:
            row = {
                field: (source.get(column) or "").strip() if column else ""
                for field, column in columns.items()
            }
            if row["village_name"] and row["lgd_code"]:
                rows.append(row)
    if not rows:
        raise ValueError(
            "{} has a header but no village rows. Download the Gumla village list from "
            "LGD Codes of Villages and save it here.".format(path)
        )
    return rows


def _feature_name(feature):
    properties = feature.get("properties") or {}
    return properties.get("name") or properties.get("name:en") or properties.get("name:hi") or ""


def _as_point(feature):
    geometry = feature.get("geometry")
    if not geometry:
        return None
    geom = shape(geometry)
    if geom.geom_type == "Point":
        return geom
    return geom.representative_point()


def _load_optional_village_boundaries(boundary):
    if not VILLAGE_BOUNDARIES.exists():
        return []
    collection = load_geojson(VILLAGE_BOUNDARIES)
    source_crs = parse_geojson_crs(collection)
    transformer = Transformer.from_crs(source_crs, "EPSG:4326", always_xy=True)
    result = []
    for feature in collection.get("features", []):
        if not feature.get("geometry"):
            continue
        geometry = transform_geometry(transformer.transform, shape(feature["geometry"]))
        if not geometry.intersects(boundary):
            continue
        properties = feature.get("properties") or {}
        name = (
            properties.get("village_name")
            or properties.get("village")
            or properties.get("name")
            or properties.get("village_name_hi")
        )
        result.append((properties.get("lgd_code") or properties.get("village_code"), normalize_name(name), geometry, properties))
    return result


def fetch_osm_village_points(boundary):
    min_lon, min_lat, max_lon, max_lat = boundary.bounds
    query = (
        '[out:json][timeout:90];('
        'node["place"~"^(village|hamlet)$"]({south},{west},{north},{east});'
        'way["place"~"^(village|hamlet)$"]({south},{west},{north},{east});'
        'relation["place"~"^(village|hamlet)$"]({south},{west},{north},{east});'
        ');out center tags;'
    ).format(south=min_lat, west=min_lon, north=max_lat, east=max_lon)
    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": OSM_USER_AGENT},
        timeout=120,
    )
    response.raise_for_status()
    features = []
    for element in response.json().get("elements", []):
        tags = element.get("tags") or {}
        name = tags.get("name") or tags.get("name:en") or tags.get("name:hi")
        point = element if element.get("type") == "node" else element.get("center")
        if not name or not point or point.get("lat") is None or point.get("lon") is None:
            continue
        geometry = Point(float(point["lon"]), float(point["lat"]))
        if not boundary.covers(geometry):
            continue
        properties = {
            "name": name,
            "name:hi": tags.get("name:hi"),
            "place": tags.get("place"),
            "osm_id": "{}{}".format(element["type"][0], element["id"]),
            "source": "OSM",
        }
        features.append(
            {"type": "Feature", "geometry": mapping(geometry), "properties": properties}
        )
    return features


def _candidate_point_index(point_features):
    index = {}
    for feature in point_features:
        name = normalize_name(_feature_name(feature))
        if name:
            index.setdefault(name, []).append(feature)
    return index


def match_village_rows(rows, osm_features, boundary_features=()):
    point_index = _candidate_point_index(osm_features)
    boundary_index = {}
    for code, name, geometry, properties in boundary_features:
        key = str(code or "").strip()
        if key:
            boundary_index.setdefault(key, []).append((geometry, properties))
        if name:
            boundary_index.setdefault(name, []).append((geometry, properties))

    features = []
    unmatched = []
    matched_count = 0
    for row in rows:
        code = str(row.get("lgd_code") or "").strip()
        name = str(row.get("village_name") or "").strip()
        normalized = normalize_name(name)
        geometry = None
        status = "unmatched"
        match_source = None
        matched_properties = {}
        boundary_matches = boundary_index.get(code) or boundary_index.get(normalized) or []
        if len(boundary_matches) == 1:
            geometry, matched_properties = boundary_matches[0]
            status, match_source = "matched", "village boundary"
        elif len(boundary_matches) > 1:
            status = "ambiguous village boundary"
        else:
            matches = point_index.get(normalized, [])
            if len(matches) == 1:
                geometry = shape(matches[0]["geometry"])
                matched_properties = matches[0].get("properties") or {}
                status, match_source = "matched", "OSM name"
            elif len(matches) > 1:
                status = "ambiguous OSM name"

        if geometry is not None:
            matched_count += 1
            geometry_json = _round_geojson_coordinates(mapping(geometry))
        else:
            geometry_json = None
            unmatched.append((name, row.get("block") or "", code, status))
        features.append(
            {
                "type": "Feature",
                "geometry": geometry_json,
                "properties": {
                    "village_name": name,
                    "village_name_hi": row.get("village_name_hi") or matched_properties.get("name:hi") or None,
                    "block": row.get("block") or None,
                    "lgd_code": code,
                    "match_status": status,
                    "match_source": match_source,
                },
            }
        )
    return features, matched_count, unmatched


def prepare_villages():
    rows = read_lgd_villages()
    boundary = load_district_boundary()
    try:
        osm_features = fetch_osm_village_points(boundary)
    except requests.RequestException as exc:
        cached_path = RAW_DIR / "gumla_osm_village_points.geojson"
        if not cached_path.exists():
            raise RuntimeError(
                "Overpass could not provide village points. Save an OSM-derived "
                "GeoJSON FeatureCollection of place=village/hamlet points inside "
                "Gumla as {} and rerun.".format(cached_path)
            ) from exc
        osm_features = load_geojson(cached_path).get("features", [])
    boundary_features = _load_optional_village_boundaries(boundary)
    features, matched_count, unmatched = match_village_rows(
        rows, osm_features, boundary_features
    )
    write_geojson(
        VILLAGE_OUTPUT,
        features,
        metadata={
            "district": DISTRICT_NAME,
            "matched": matched_count,
            "total": len(features),
            "location_method": "village boundary where supplied; otherwise unique exact OSM name match",
        },
    )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_lines = [
        "Village location matching report for {}".format(DISTRICT_NAME),
        "Matched: {} / {}".format(matched_count, len(features)),
        "Unmatched: {}".format(len(unmatched)),
        "Blocks in source: {}".format(
            len({row["block"] for row in rows if row.get("block")})
        ),
        "",
    ]
    report_lines.extend(
        "{} | block={} | LGD={} | {}".format(name, block, code, status)
        for name, block, code, status in unmatched
    )
    VILLAGE_MATCH_REPORT.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(report_lines[0])
    print(report_lines[1])
    print(report_lines[2])
    for name, block, code, status in unmatched:
        print("UNMATCHED: {} | {} | {} | {}".format(name, block, code, status))


def export_earth_engine_inputs():
    try:
        import ee
    except ImportError as exc:
        raise RuntimeError(
            "Earth Engine export requires earthengine-api. Install model/requirements.txt, "
            "run `earthengine authenticate`, then retry."
        ) from exc
    try:
        ee.Initialize()
    except Exception as exc:
        raise RuntimeError(
            "Earth Engine is not initialized. Run `earthengine authenticate` and "
            "complete the account/project setup before exporting."
        ) from exc

    boundary = load_district_boundary()
    images = build_earth_engine_images(ee)
    geometry = ee.Geometry(mapping(boundary))
    for name, image in images.items():
        scale = GEE_EXPORT_SCALE_M[name]
        task = ee.batch.Export.image.toDrive(
            image=image.clip(geometry),
            description="gumla_phase2_{}".format(name),
            folder=EE_EXPORT_FOLDER,
            fileNamePrefix=PHASE2_EXPORTS[name],
            region=geometry,
            scale=scale,
            crs=PROJECT_CRS,
            maxPixels=1e13,
            fileFormat="GeoTIFF",
        )
        task.start()
        print("Queued {} ({} m): {}".format(name, scale, task.id))
    print(
        "Download the queued GeoTIFFs from Google Drive folder '{}' into {}.".format(
            EE_EXPORT_FOLDER, RAW_DIR
        )
    )


def _required_analysis_files():
    names = [
        PHASE1_EXPORTS["crop_class"],
        PHASE1_EXPORTS["perennial_water"],
        PHASE1_EXPORTS["groundwater_class"],
        PHASE1_EXPORTS["structure_suitability"],
        PHASE1_EXPORTS["candidate_points"],
    ]
    names.extend(PHASE2_EXPORTS.values())
    return [RAW_DIR / name for name in names]


def _analysis_grid(reference_path, resolution=ANALYSIS_RESOLUTION_M):
    with rasterio.open(reference_path) as source:
        if not source.crs:
            raise ValueError("{} has no CRS".format(reference_path))
        left, bottom, right, top = transform_bounds(
            source.crs, PROJECT_CRS, *source.bounds, densify_pts=21
        )
    left = math.floor(left / resolution) * resolution
    top = math.ceil(top / resolution) * resolution
    width = max(1, int(math.ceil((right - left) / resolution)))
    height = max(1, int(math.ceil((top - bottom) / resolution)))
    return from_origin(left, top, resolution, resolution), width, height


def _read_aligned(path, grid_transform, width, height, categorical):
    destination = np.zeros((height, width), dtype=np.float32)
    if not categorical:
        destination.fill(np.nan)
    with rasterio.open(path) as source:
        if not source.crs:
            raise ValueError("{} has no CRS".format(path))
        reproject(
            source=rasterio.band(source, 1),
            destination=destination,
            src_transform=source.transform,
            src_crs=source.crs,
            src_nodata=source.nodata,
            dst_transform=grid_transform,
            dst_crs=PROJECT_CRS,
            dst_nodata=0 if categorical else np.nan,
            resampling=Resampling.nearest if categorical else Resampling.average,
        )
    return destination


def _project_boundary(boundary):
    return transform_geometry(
        Transformer.from_crs("EPSG:4326", PROJECT_CRS, always_xy=True).transform,
        boundary,
    )


def _load_analysis_inputs():
    missing = [path for path in _required_analysis_files() if not path.is_file()]
    if not DISTRICT_BOUNDARY.is_file():
        missing.append(DISTRICT_BOUNDARY)
    if missing:
        names = ", ".join(str(path.relative_to(Path(__file__).resolve().parents[1])) for path in missing)
        raise FileNotFoundError(
            "Phase 2 analysis needs these files in data/raw/: {}. Run "
            "`python -m model.phase2_layers --export-ee` for the additional EE rasters; "
            "download the Phase 1 exports from Earth Engine/Drive as documented in README.md."
            .format(names)
        )

    reference = RAW_DIR / PHASE1_EXPORTS["crop_class"]
    grid_transform, width, height = _analysis_grid(reference)
    definitions = {
        PHASE1_EXPORTS["crop_class"]: True,
        PHASE1_EXPORTS["perennial_water"]: True,
        PHASE1_EXPORTS["groundwater_class"]: True,
        PHASE1_EXPORTS["structure_suitability"]: True,
        PHASE2_EXPORTS["soil_texture"]: True,
        PHASE2_EXPORTS["worldcover"]: True,
    }
    definitions.update({filename: False for key, filename in PHASE2_EXPORTS.items() if key not in ("soil_texture", "worldcover")})
    arrays = {
        name: _read_aligned(RAW_DIR / name, grid_transform, width, height, categorical)
        for name, categorical in definitions.items()
    }
    boundary_collection = load_geojson(DISTRICT_BOUNDARY)
    boundary_geometries = [
        shape(feature["geometry"])
        for feature in boundary_collection["features"]
        if feature.get("geometry")
    ]
    if not boundary_geometries:
        raise ValueError("{} contains no geometry".format(DISTRICT_BOUNDARY))
    boundary_wgs84 = unary_union(boundary_geometries)
    boundary_projected = _project_boundary(boundary_wgs84)
    boundary_mask = rasterize(
        [(mapping(boundary_projected), 1)],
        out_shape=(height, width),
        transform=grid_transform,
        fill=0,
        dtype="uint8",
    ).astype(bool)
    return arrays, grid_transform, width, height, boundary_wgs84, boundary_projected, boundary_mask


def _majority(values):
    values = values[np.isfinite(values) & (values > 0)]
    if values.size == 0:
        return None
    unique, counts = np.unique(values.astype(np.int32), return_counts=True)
    return int(unique[np.argmax(counts)])


def _mean(values):
    values = values[np.isfinite(values)]
    return float(np.mean(values)) if values.size else None


def _range_score(value, rule):
    if value is None or not math.isfinite(float(value)):
        return None
    minimum = float(rule["min"])
    optimum_min = float(rule["opt_min"])
    optimum_max = float(rule["opt_max"])
    maximum = float(rule["max"])
    value = float(value)
    if value < minimum or value > maximum:
        return 0.0
    if optimum_min <= value <= optimum_max:
        return 100.0
    if value < optimum_min:
        return 100.0 if optimum_min == minimum else 100.0 * (value - minimum) / (optimum_min - minimum)
    return 100.0 if maximum == optimum_max else 100.0 * (maximum - value) / (maximum - optimum_max)


def score_crops(features, rule_rows):
    """Score each crop/season as a weighted 0-100 suitability estimate."""
    grouped = {}
    for rule in rule_rows:
        grouped.setdefault((rule["season"], rule["crop_id"]), []).append(rule)
    scores = {}
    for (season, crop_id), rules in grouped.items():
        weighted_score = 0.0
        total_weight = 0.0
        for rule in rules:
            value = features.get(rule["feature"])
            if value is None:
                continue
            if rule["rule_type"] == "range":
                score = _range_score(value, rule)
            elif rule["rule_type"] == "categorical":
                allowed = {item.strip() for item in rule["categories"].split("|") if item.strip()}
                score = 100.0 if str(int(round(float(value)))) in allowed else 0.0
            else:
                raise ValueError("Unknown rule type: {}".format(rule["rule_type"]))
            weight = float(rule["weight"])
            weighted_score += score * weight
            total_weight += weight
        if total_weight:
            scores.setdefault(season, {})[crop_id] = round(weighted_score / total_weight, 1)
    return scores


def load_crop_rules(path=CROP_RULES_CSV):
    with Path(path).open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    required = {
        "crop_id", "season", "feature", "rule_type", "min",
        "opt_min", "opt_max", "max", "categories", "weight", "comment",
    }
    if not rows or not required.issubset(rows[0]):
        raise ValueError("{} is missing crop rule columns or rows".format(path))
    for row in rows:
        if row["rule_type"] not in ("range", "categorical"):
            raise ValueError("Invalid rule_type in {}: {}".format(path, row["rule_type"]))
        if row["rule_type"] == "range" and row["feature"] not in NUMERIC_RULE_FEATURES:
            raise ValueError("Unsupported numeric feature in crop rules: {}".format(row["feature"]))
        if not row["comment"].strip():
            raise ValueError("Each crop rule must have a comment: {}".format(row))
    return rows


def _hexagon(cx, cy, edge):
    return Polygon(
        [
            (
                cx + edge * math.cos(math.radians(angle)),
                cy + edge * math.sin(math.radians(angle)),
            )
            for angle in range(0, 360, 60)
        ]
    )


def _hexes_in_boundary(boundary, edge):
    min_x, min_y, max_x, max_y = boundary.bounds
    row_spacing = math.sqrt(3) * edge
    col_spacing = 1.5 * edge
    row = 0
    center_y = min_y - row_spacing
    while center_y <= max_y + row_spacing:
        center_x = min_x - col_spacing + (col_spacing / 2 if row % 2 else 0)
        while center_x <= max_x + col_spacing:
            polygon = _hexagon(center_x, center_y, edge)
            if polygon.intersects(boundary):
                clipped = polygon.intersection(boundary)
                if not clipped.is_empty and clipped.area > 0:
                    yield clipped
            center_x += col_spacing
        center_y += row_spacing
        row += 1


def _geometry_window(geometry, grid_transform, width, height, resolution):
    left = grid_transform.c
    top = grid_transform.f
    min_x, min_y, max_x, max_y = geometry.bounds
    col_start = max(0, int(math.floor((min_x - left) / resolution)))
    col_stop = min(width, int(math.ceil((max_x - left) / resolution)))
    row_start = max(0, int(math.floor((top - max_y) / resolution)))
    row_stop = min(height, int(math.ceil((top - min_y) / resolution)))
    if row_start >= row_stop or col_start >= col_stop:
        return None
    transform = grid_transform @ Affine.translation(col_start, row_start)
    return row_start, row_stop, col_start, col_stop, transform


def _component_count(labels, window, mask):
    row_start, row_stop, col_start, col_stop, _transform = window
    values = labels[row_start:row_stop, col_start:col_stop][mask]
    values = np.unique(values[values > 0])
    return int(values.size)


def _candidate_points_projected(path):
    if not path.is_file():
        return []
    collection = load_geojson(path)
    source_crs = parse_geojson_crs(collection)
    transformer = Transformer.from_crs(source_crs, PROJECT_CRS, always_xy=True)
    points = []
    for feature in collection.get("features", []):
        geometry = feature.get("geometry")
        if not geometry or geometry.get("type") != "Point":
            continue
        point = transform_geometry(transformer.transform, shape(geometry))
        points.append((point, (feature.get("properties") or {}).copy()))
    return points


def _round_or_none(value, digits=1):
    if value is None or not math.isfinite(float(value)):
        return None
    return round(float(value), digits)


def build_hex_summary(arrays, grid_transform, width, height, boundary_projected, boundary_mask, candidate_points, rules):
    resolution = ANALYSIS_RESOLUTION_M
    crop = arrays[PHASE1_EXPORTS["crop_class"]]
    water = arrays[PHASE1_EXPORTS["perennial_water"]]
    groundwater = arrays[PHASE1_EXPORTS["groundwater_class"]]
    structures = arrays[PHASE1_EXPORTS["structure_suitability"]]
    water_distance = ndimage.distance_transform_edt(
        ~(np.isfinite(water) & (water == 1)), sampling=(resolution, resolution)
    )
    structure_labels = {
        code: ndimage.label(np.isfinite(structures) & (structures == code), structure=np.ones((3, 3)))[0]
        for code in (3, 4)
    }
    transformer = Transformer.from_crs(PROJECT_CRS, "EPSG:4326", always_xy=True)
    pixel_area_ha = resolution * resolution / 10000.0
    features = []
    for index, hex_geometry in enumerate(_hexes_in_boundary(boundary_projected, HEX_EDGE_M), start=1):
        window = _geometry_window(hex_geometry, grid_transform, width, height, resolution)
        if not window:
            continue
        row_start, row_stop, col_start, col_stop, local_transform = window
        mask = geometry_mask(
            [mapping(hex_geometry)],
            out_shape=(row_stop - row_start, col_stop - col_start),
            transform=local_transform,
            invert=True,
        )
        mask &= boundary_mask[row_start:row_stop, col_start:col_stop]
        if not np.any(mask):
            continue

        crop_values = crop[row_start:row_stop, col_start:col_stop]
        water_values = water[row_start:row_stop, col_start:col_stop]
        gw_values = groundwater[row_start:row_stop, col_start:col_stop]
        structure_values = structures[row_start:row_stop, col_start:col_stop]

        cropland = mask & np.isin(crop_values, (1, 2, 3))
        fallow = mask & (crop_values == 1)
        double_crop = mask & (crop_values == 2)
        water_pixels = mask & (water_values == 1)
        texture_class = _majority(
            arrays[PHASE2_EXPORTS["soil_texture"]][row_start:row_stop, col_start:col_stop][mask]
        )
        gw_class = _majority(gw_values[mask])
        site_counts = {
            "solar_lift": sum(
                1 for point, properties in candidate_points
                if properties.get("type") == "solar_lift_source" and hex_geometry.covers(point)
            ),
            "check_dam": sum(
                1 for point, properties in candidate_points
                if properties.get("type") == "check_dam" and hex_geometry.covers(point)
            ),
            "dug_well": _component_count(structure_labels[3], window, mask),
            "farm_pond": _component_count(structure_labels[4], window, mask),
        }
        feature_values = {
            "soil_texture_class": texture_class,
            "ph": _mean(arrays[PHASE2_EXPORTS["ph"]][row_start:row_stop, col_start:col_stop][mask]),
            "slope_deg": _mean(arrays[PHASE2_EXPORTS["slope"]][row_start:row_stop, col_start:col_stop][mask]),
            "hand_m": _mean(arrays[PHASE2_EXPORTS["hand"]][row_start:row_stop, col_start:col_stop][mask]),
            "water_distance_m": _mean(water_distance[row_start:row_stop, col_start:col_stop][mask]),
            "groundwater_class": gw_class,
        }
        crop_scores = {}
        for season, rainfall_key in (
            ("kharif", "rainfall_kharif"),
            ("rabi", "rainfall_rabi"),
            ("perennial", "rainfall_annual"),
        ):
            seasonal_features = dict(feature_values)
            seasonal_features["rainfall_mm"] = _mean(
                arrays[PHASE2_EXPORTS[rainfall_key]][row_start:row_stop, col_start:col_stop][mask]
            )
            crop_scores[season] = score_crops(seasonal_features, rules).get(season, {})

        properties = {
            "hex_id": "GUM-{:06d}".format(index),
            "area_ha": _round_or_none(int(np.count_nonzero(mask)) * pixel_area_ha),
            "cropland_ha": _round_or_none(int(np.count_nonzero(cropland)) * pixel_area_ha),
            "rabi_fallow_ha": _round_or_none(int(np.count_nonzero(fallow)) * pixel_area_ha),
            "double_crop_ha": _round_or_none(int(np.count_nonzero(double_crop)) * pixel_area_ha),
            "water_ha": _round_or_none(int(np.count_nonzero(water_pixels)) * pixel_area_ha),
            "gw_class": gw_class,
            "solar_lift_count": site_counts["solar_lift"],
            "check_dam_count": site_counts["check_dam"],
            "dug_well_count": site_counts["dug_well"],
            "farm_pond_count": site_counts["farm_pond"],
            "soil_texture_class": texture_class,
            "soil_texture": TEXTURE_NAMES.get(texture_class),
            "clay_pct": _round_or_none(_mean(arrays[PHASE2_EXPORTS["clay_pct"]][row_start:row_stop, col_start:col_stop][mask])),
            "sand_pct": _round_or_none(_mean(arrays[PHASE2_EXPORTS["sand_pct"]][row_start:row_stop, col_start:col_stop][mask])),
            "organic_carbon_gkg": _round_or_none(_mean(arrays[PHASE2_EXPORTS["organic_carbon"]][row_start:row_stop, col_start:col_stop][mask]), 2),
            "ph": _round_or_none(feature_values["ph"], 2),
            "slope_deg": _round_or_none(feature_values["slope_deg"], 2),
            "hand_m": _round_or_none(feature_values["hand_m"], 1),
            "water_distance_m": _round_or_none(feature_values["water_distance_m"], 0),
            "rainfall_kharif_mm": _round_or_none(_mean(arrays[PHASE2_EXPORTS["rainfall_kharif"]][row_start:row_stop, col_start:col_stop][mask])),
            "rainfall_rabi_mm": _round_or_none(_mean(arrays[PHASE2_EXPORTS["rainfall_rabi"]][row_start:row_stop, col_start:col_stop][mask])),
            "rainfall_annual_mm": _round_or_none(_mean(arrays[PHASE2_EXPORTS["rainfall_annual"]][row_start:row_stop, col_start:col_stop][mask])),
            "upstream_area_km2": _round_or_none(_mean(arrays[PHASE2_EXPORTS["upstream_area"]][row_start:row_stop, col_start:col_stop][mask]), 3),
            "suitability": crop_scores,
        }
        geometry_wgs84 = transform_geometry(transformer.transform, hex_geometry)
        features.append(
            {
                "type": "Feature",
                "geometry": _round_geojson_coordinates(mapping(geometry_wgs84)),
                "properties": properties,
            }
        )

    size = write_geojson(
        HEX_OUTPUT,
        features,
        metadata={
            "district": DISTRICT_NAME,
            "cell_edge_m": HEX_EDGE_M,
            "analysis_resolution_m": resolution,
            "suitability_note": "Rule-based model estimate (0-100), not probability or field verification.",
            "crop_rules": str(CROP_RULES_CSV.name),
        },
    )
    if size > MAX_HEX_GEOJSON_BYTES:
        raise ValueError(
            "hex_summary.geojson is {:.2f} MB (limit 5 MB). Use FlatGeobuf or "
            "simplify the 500 m grid before publishing.".format(size / (1024 * 1024))
        )
    return features


def _nearest_fallow_cluster(labels, source_row, source_col, radius_cells):
    row_start = max(0, source_row - radius_cells)
    row_stop = min(labels.shape[0], source_row + radius_cells + 1)
    col_start = max(0, source_col - radius_cells)
    col_stop = min(labels.shape[1], source_col + radius_cells + 1)
    local = labels[row_start:row_stop, col_start:col_stop]
    coords = np.argwhere(local > 0)
    if not coords.size:
        return None
    coords[:, 0] += row_start
    coords[:, 1] += col_start
    distances = np.hypot(coords[:, 0] - source_row, coords[:, 1] - source_col)
    within = distances * ANALYSIS_RESOLUTION_M <= MAX_ROUTE_TO_FALLOW_M
    if not np.any(within):
        return None
    coords = coords[within]
    distances = distances[within]
    labels_here = labels[coords[:, 0], coords[:, 1]]
    best_position = int(np.argmin(distances))
    target_label = int(labels_here[best_position])
    target_coords = coords[labels_here == target_label]
    target_distances = np.hypot(
        target_coords[:, 0] - source_row, target_coords[:, 1] - source_col
    )
    target = target_coords[int(np.argmin(target_distances))]
    return target_label, (int(target[0]), int(target[1]))


def _build_route_graph(slope, elevation, landcover, bounds, start, target):
    row_start, row_stop, col_start, col_stop = bounds
    local_slope = slope[row_start:row_stop, col_start:col_stop]
    local_elevation = elevation[row_start:row_stop, col_start:col_stop]
    local_cover = landcover[row_start:row_stop, col_start:col_stop]
    graph = nx.DiGraph()
    allowed = (
        np.isfinite(local_slope)
        & np.isfinite(local_elevation)
        & np.isfinite(local_cover)
        & (local_cover > 0)
        & ~np.isin(local_cover, WORLD_COVER_BARRIERS)
    )
    local_start = (start[0] - row_start, start[1] - col_start)
    local_target = (target[0] - row_start, target[1] - col_start)
    if not allowed[local_start]:
        allowed[local_start] = True
    if not allowed[local_target]:
        allowed[local_target] = True

    rows, cols = np.where(allowed)
    nodes = set(zip(rows.tolist(), cols.tolist()))
    for row, col in nodes:
        graph.add_node((row, col))
    factors = ROUTE_LANDCOVER_FACTORS
    for row, col in nodes:
        source_elevation = float(local_elevation[row, col])
        source_slope = max(0.0, float(local_slope[row, col]))
        source_cover = int(local_cover[row, col])
        for delta_row in (-1, 0, 1):
            for delta_col in (-1, 0, 1):
                if delta_row == 0 and delta_col == 0:
                    continue
                neighbor = (row + delta_row, col + delta_col)
                if neighbor not in nodes:
                    continue
                destination_elevation = float(local_elevation[neighbor])
                destination_slope = max(0.0, float(local_slope[neighbor]))
                destination_cover = int(local_cover[neighbor])
                distance = ANALYSIS_RESOLUTION_M * (
                    math.sqrt(2) if delta_row and delta_col else 1.0
                )
                uphill = max(0.0, destination_elevation - source_elevation)
                land_factor = (
                    factors.get(source_cover, 1.25)
                    + factors.get(destination_cover, 1.25)
                ) / 2.0
                slope_factor = 1.0 + (source_slope + destination_slope) / 90.0
                cost = distance * land_factor * slope_factor + uphill * ROUTE_UPHILL_COST_PER_M
                graph.add_edge((row, col), neighbor, weight=cost)
    return graph, local_start, local_target, (row_start, col_start)


def build_routes(arrays, grid_transform, boundary_mask, candidate_points):
    crop = arrays[PHASE1_EXPORTS["crop_class"]]
    slope = arrays[PHASE2_EXPORTS["slope"]]
    elevation = arrays[PHASE2_EXPORTS["elevation"]]
    landcover = arrays[PHASE2_EXPORTS["worldcover"]]
    fallow_mask = np.isfinite(crop) & (crop == 1) & boundary_mask
    labels, _count = ndimage.label(fallow_mask, structure=np.ones((3, 3)))
    transformer_to_wgs84 = Transformer.from_crs(PROJECT_CRS, "EPSG:4326", always_xy=True)
    radius_cells = int(math.ceil(MAX_ROUTE_TO_FALLOW_M / ANALYSIS_RESOLUTION_M))
    padding = int(math.ceil(ROUTE_MAX_DETOUR_M / ANALYSIS_RESOLUTION_M))
    route_features = []
    unmatched = []

    for sequence, (point, properties) in enumerate(candidate_points, start=1):
        source_type = properties.get("type")
        if source_type not in ("solar_lift_source", "check_dam"):
            continue
        source_col_float, source_row_float = (~grid_transform) @ (point.x, point.y)
        source_row, source_col = int(round(source_row_float)), int(round(source_col_float))
        if not (0 <= source_row < crop.shape[0] and 0 <= source_col < crop.shape[1]):
            unmatched.append((sequence, source_type, "outside district raster"))
            continue
        nearest = _nearest_fallow_cluster(labels, source_row, source_col, radius_cells)
        if not nearest:
            unmatched.append((sequence, source_type, "no rabi-fallow cluster within 2 km"))
            continue
        target_label, target = nearest
        cluster_size = int(np.count_nonzero(labels == target_label))
        row_start = max(0, min(source_row, target[0]) - padding)
        row_stop = min(crop.shape[0], max(source_row, target[0]) + padding + 1)
        col_start = max(0, min(source_col, target[1]) - padding)
        col_stop = min(crop.shape[1], max(source_col, target[1]) + padding + 1)
        bounds = (row_start, row_stop, col_start, col_stop)
        graph, local_start, local_target, offset = _build_route_graph(
            slope, elevation, landcover, bounds, (source_row, source_col), target
        )
        try:
            path = nx.astar_path(
                graph,
                local_start,
                local_target,
                heuristic=lambda a, b: ANALYSIS_RESOLUTION_M * math.hypot(a[0] - b[0], a[1] - b[1]),
                weight="weight",
            )
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            unmatched.append((sequence, source_type, "no route around land-cover barriers"))
            continue

        global_path = [(row + offset[0], col + offset[1]) for row, col in path]
        elevations = [float(arrays[PHASE2_EXPORTS["elevation"]][row, col]) for row, col in global_path]
        differences = np.diff(elevations)
        elevation_gain = float(np.maximum(differences, 0).sum()) if differences.size else 0.0
        gravity = bool(np.all(differences <= 0.1))
        length = sum(
            ANALYSIS_RESOLUTION_M * (
                math.sqrt(2) if first[0] != second[0] and first[1] != second[1] else 1.0
            )
            for first, second in zip(global_path, global_path[1:])
        )
        coordinates = []
        for row, col in global_path:
            x, y = xy(grid_transform, row, col, offset="center")
            lon, lat = transformer_to_wgs84.transform(x, y)
            coordinates.append([round(lon, 5), round(lat, 5)])
        line = LineString(coordinates)
        route_features.append(
            {
                "type": "Feature",
                "geometry": mapping(line),
                "properties": {
                    "route_id": "GUM-R{:05d}".format(sequence),
                    "source_type": source_type,
                    "route_type": "gravity canal" if gravity else "pipeline (pumped)",
                    "length_m": round(length, 1),
                    "elevation_gain_m": round(elevation_gain, 1),
                    "fallow_ha_served": round(cluster_size * ANALYSIS_RESOLUTION_M ** 2 / 10000, 1),
                },
            }
        )

    write_geojson(
        ROUTE_OUTPUT,
        route_features,
        metadata={
            "district": DISTRICT_NAME,
            "algorithm": "NetworkX A* on a directed 8-neighbour 90 m grid",
            "barriers": list(WORLD_COVER_BARRIERS),
            "max_source_to_fallow_m": MAX_ROUTE_TO_FALLOW_M,
            "warning": "Indicative routes only; verify elevation, land access, and feasibility on the ground.",
        },
    )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with ROUTE_REPORT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("candidate_number", "source_type", "reason"))
        writer.writerows(unmatched)
    return route_features, unmatched


def build_phase2_analysis():
    arrays, grid_transform, width, height, _boundary_wgs84, boundary_projected, boundary_mask = _load_analysis_inputs()
    rules = load_crop_rules()
    candidate_path = RAW_DIR / PHASE1_EXPORTS["candidate_points"]
    candidate_points = _candidate_points_projected(candidate_path)
    hex_features = build_hex_summary(
        arrays,
        grid_transform,
        width,
        height,
        boundary_projected,
        boundary_mask,
        candidate_points,
        rules,
    )
    routes, unmatched = build_routes(
        arrays, grid_transform, boundary_mask, candidate_points
    )
    print("Wrote {} hex summaries to {}".format(len(hex_features), HEX_OUTPUT))
    print("Wrote {} routes to {}; {} candidates had no route.".format(
        len(routes), ROUTE_OUTPUT, len(unmatched)
    ))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--villages", action="store_true", help="match LGD village records to boundaries/OSM points")
    mode.add_argument("--export-ee", action="store_true", help="queue Phase 2 terrain, soil, land-cover and rainfall exports to Drive")
    mode.add_argument("--analysis", action="store_true", help="build routes.geojson and hex_summary.geojson from downloaded rasters")
    args = parser.parse_args(argv)
    if args.villages:
        prepare_villages()
    elif args.export_ee:
        export_earth_engine_inputs()
    else:
        build_phase2_analysis()


if __name__ == "__main__":
    main()
