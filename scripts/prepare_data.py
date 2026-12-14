#!/usr/bin/env python3
"""Convert Gumla model exports into static web map tiles and data files."""

import csv
import json
import math
import os
import stat
import shutil
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, transform_bounds, reproject
from pyproj import Transformer


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "site" / "data"
ZOOMS = range(9, 15)
TILE_SIZE = 256
WEB_LIMIT = 20037508.342789244


def remove_generated_folder(path):
    def make_writable_and_retry(function, target, _error):
        os.chmod(target, stat.S_IWRITE)
        function(target)

    shutil.rmtree(path, onerror=make_writable_and_retry)


RASTERS = {
    "gumla_crop_class.tif": {
        "folder": "crop",
        "colors": {1: "#e3412f", 2: "#2a9d3c", 3: "#c9c9c9"},
    },
    "gumla_perennial_water.tif": {
        "folder": "water",
        "colors": {1: "#1f6fd1"},
    },
    "gumla_gw_potential.tif": {
        "folder": "groundwater",
        "colors": {1: "#f4d35e", 2: "#7fb069", 3: "#1b4965"},
    },
    "gumla_suitability.tif": {
        "folder": "structures",
        "colors": {1: "#f28c28", 2: "#7b2cbf", 3: "#1d7874", 4: "#7cb518"},
    },
}


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def tile_x(longitude, zoom):
    return int(math.floor((longitude + 180.0) / 360.0 * (2**zoom)))


def tile_y(latitude, zoom):
    latitude = max(-85.05112878, min(85.05112878, latitude))
    radians = math.radians(latitude)
    return int(math.floor((1.0 - math.asinh(math.tan(radians)) / math.pi) / 2.0 * (2**zoom)))


def write_raster_tiles(source_path, folder, colors):
    color_values = {key: hex_rgb(value) for key, value in colors.items()}
    count = 0
    with rasterio.open(source_path) as source:
        if not source.crs:
            raise ValueError("{} has no CRS".format(source_path.name))
        bounds = transform_bounds(source.crs, "EPSG:3857", *source.bounds, densify_pts=21)
        min_x, min_y, max_x, max_y = bounds
        min_x = max(-WEB_LIMIT, min_x)
        max_x = min(WEB_LIMIT, max_x)
        min_y = max(-WEB_LIMIT, min_y)
        max_y = min(WEB_LIMIT, max_y)

        for zoom in ZOOMS:
            tile_count = 2**zoom
            x_min = max(0, tile_x(math.degrees(min_x / 6378137.0), zoom))
            x_max = min(tile_count - 1, tile_x(math.degrees(max_x / 6378137.0), zoom))
            lat_max = math.degrees(math.atan(math.sinh(max_y / 6378137.0)))
            lat_min = math.degrees(math.atan(math.sinh(min_y / 6378137.0)))
            y_min = max(0, tile_y(lat_max, zoom))
            y_max = min(tile_count - 1, tile_y(lat_min, zoom))

            for x in range(x_min, x_max + 1):
                for y in range(y_min, y_max + 1):
                    tile_span = 2.0 * WEB_LIMIT / tile_count
                    left = -WEB_LIMIT + x * tile_span
                    right = left + tile_span
                    top = WEB_LIMIT - y * tile_span
                    bottom = top - tile_span
                    values = np.zeros((TILE_SIZE, TILE_SIZE), dtype=np.uint8)
                    reproject(
                        source=rasterio.band(source, 1),
                        destination=values,
                        src_transform=source.transform,
                        src_crs=source.crs,
                        src_nodata=source.nodata,
                        dst_transform=from_bounds(left, bottom, right, top, TILE_SIZE, TILE_SIZE),
                        dst_crs="EPSG:3857",
                        dst_nodata=0,
                        resampling=Resampling.nearest,
                    )

                    rgba = np.zeros((TILE_SIZE, TILE_SIZE, 4), dtype=np.uint8)
                    for value, rgb in color_values.items():
                        mask = values == value
                        rgba[mask, :3] = rgb
                        rgba[mask, 3] = 220

                    path = OUT / folder / str(zoom) / str(x) / "{}.png".format(y)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    Image.fromarray(rgba, mode="RGBA").save(path, optimize=True)
                    count += 1
    print("{}: wrote {} tiles".format(folder, count))


def transform_coordinates(coordinates, transformer):
    if not coordinates:
        return coordinates
    if isinstance(coordinates[0], (int, float)):
        longitude, latitude = transformer.transform(coordinates[0], coordinates[1])
        return [round(longitude, 5), round(latitude, 5)] + coordinates[2:]
    return [transform_coordinates(item, transformer) for item in coordinates]


def first_coordinate(value):
    if isinstance(value, (list, tuple)) and value and isinstance(value[0], (int, float)):
        return value
    if isinstance(value, (list, tuple)):
        for item in value:
            found = first_coordinate(item)
            if found:
                return found
    return None


def reproject_geojson(source_path, output_path):
    with source_path.open(encoding="utf-8") as file:
        collection = json.load(file)
    declared_crs = (
        collection.get("crs", {}).get("properties", {}).get("name")
        if isinstance(collection.get("crs"), dict)
        else None
    )
    sample_coordinate = None
    for feature in collection.get("features", []):
        geometry = feature.get("geometry") or {}
        if geometry.get("type") == "GeometryCollection":
            geometries = geometry.get("geometries", [])
            sample_coordinate = first_coordinate(
                [part.get("coordinates") for part in geometries if part]
            )
        else:
            sample_coordinate = first_coordinate(geometry.get("coordinates"))
        if sample_coordinate:
            break
    if declared_crs:
        source_crs = declared_crs
    elif sample_coordinate and (
        abs(sample_coordinate[0]) > 180 or abs(sample_coordinate[1]) > 90
    ):
        source_crs = "EPSG:32645"
    else:
        source_crs = "EPSG:4326"
    transformer = Transformer.from_crs(source_crs, "EPSG:4326", always_xy=True)
    for feature in collection.get("features", []):
        geometry = feature.get("geometry")
        if geometry:
            if geometry.get("type") == "GeometryCollection":
                for part in geometry.get("geometries", []):
                    if part:
                        part["coordinates"] = transform_coordinates(part.get("coordinates"), transformer)
            else:
                geometry["coordinates"] = transform_coordinates(geometry.get("coordinates"), transformer)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(collection, ensure_ascii=False), encoding="utf-8")
    print("Wrote {}".format(output_path))


def normalize_number(value):
    if value is None or value.strip() == "":
        return None
    try:
        return float(value)
    except ValueError:
        return value


def load_summary():
    csv_path = RAW / "gumla_units_summary.csv"
    if not csv_path.exists():
        return []
    with csv_path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        for key, value in list(row.items()):
            row[key] = normalize_number(value) if key != "name" else value
        if not row.get("name"):
            row["name"] = row.get("village") or row.get("village_name") or "Unnamed village"
        row["latitude"] = row.get("latitude", row.get("lat"))
        row["longitude"] = row.get("longitude", row.get("lon", row.get("lng")))
    return rows


def add_optional_village_locations(villages):
    """Attach boundaries from an optional WGS84 GeoJSON file, without inventing locations."""
    path = RAW / "gumla_villages.geojson"
    if not path.exists():
        return villages
    with path.open(encoding="utf-8") as file:
        collection = json.load(file)
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32645", always_xy=True)
    to_wgs = Transformer.from_crs("EPSG:32645", "EPSG:4326", always_xy=True)
    indexed = {str(row["name"]).strip().casefold(): row for row in villages}
    for feature in collection.get("features", []):
        properties = feature.get("properties") or {}
        name = properties.get("name") or properties.get("village") or properties.get("village_name")
        geometry = feature.get("geometry") or {}
        if not name or not geometry.get("coordinates"):
            continue
        points = []

        def gather(value):
            if isinstance(value, (list, tuple)) and value and isinstance(value[0], (int, float)):
                points.append(value[:2])
            elif isinstance(value, (list, tuple)):
                for child in value:
                    gather(child)

        gather(geometry["coordinates"])
        if not points:
            continue
        projected = [to_utm.transform(point[0], point[1]) for point in points]
        center = to_wgs.transform(
            (min(point[0] for point in projected) + max(point[0] for point in projected)) / 2,
            (min(point[1] for point in projected) + max(point[1] for point in projected)) / 2,
        )
        village = indexed.get(str(name).strip().casefold())
        if village:
            village["latitude"] = round(center[1], 5)
            village["longitude"] = round(center[0], 5)
    return villages


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    missing = [name for name in RASTERS if not (RAW / name).is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing raster exports in {}: {}".format(RAW, ", ".join(missing))
        )
    for settings in RASTERS.values():
        tile_folder = OUT / settings["folder"]
        if tile_folder.exists():
            remove_generated_folder(tile_folder)
    for filename, settings in RASTERS.items():
        write_raster_tiles(RAW / filename, settings["folder"], settings["colors"])

    candidates_path = RAW / "gumla_candidate_points.geojson"
    if candidates_path.exists():
        reproject_geojson(candidates_path, OUT / "candidates.geojson")
    else:
        (OUT / "candidates.geojson").write_text(
            '{"type":"FeatureCollection","features":[]}', encoding="utf-8"
        )

    villages = add_optional_village_locations(load_summary())
    (OUT / "villages.json").write_text(
        json.dumps(villages, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Wrote {} village summary records".format(len(villages)))


if __name__ == "__main__":
    main()
