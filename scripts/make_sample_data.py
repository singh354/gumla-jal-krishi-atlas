#!/usr/bin/env python3
"""Create small, obviously fictional XYZ tiles and data for local site previews."""

import json
import math
import os
import stat
import shutil
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "data"
CENTER = (23.04, 84.54)
ZOOMS = range(9, 15)
TILE_SIZE = 256


def remove_generated_folder(path):
    def make_writable_and_retry(function, target, _error):
        os.chmod(target, stat.S_IWRITE)
        function(target)

    shutil.rmtree(path, onerror=make_writable_and_retry)


def tile_xy(latitude, longitude, zoom):
    count = 2**zoom
    latitude = max(-85.05112878, min(85.05112878, latitude))
    x = (longitude + 180.0) / 360.0 * count
    radians = math.radians(latitude)
    y = (1.0 - math.asinh(math.tan(radians)) / math.pi) / 2.0 * count
    return x, y


def tile_pixel(point, x, y, zoom):
    px, py = tile_xy(point[0], point[1], zoom)
    return (round((px - x) * TILE_SIZE), round((py - y) * TILE_SIZE))


def save_layer_tile(layer, zoom, x, y, draw_shapes):
    image = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for points, color in draw_shapes:
        draw.polygon([tile_pixel(point, x, y, zoom) for point in points], fill=color)
    path = OUT / layer / str(zoom) / str(x) / "{}.png".format(y)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)


def make_polygons():
    crop = [
        ([(23.016, 84.510), (23.022, 84.513), (23.021, 84.519), (23.015, 84.517)], "#e3412f"),
        ([(23.025, 84.522), (23.032, 84.524), (23.031, 84.531), (23.024, 84.529)], "#2a9d3c"),
        ([(23.035, 84.505), (23.042, 84.507), (23.040, 84.515), (23.034, 84.513)], "#c9c9c9"),
        ([(23.045, 84.531), (23.052, 84.534), (23.050, 84.541), (23.044, 84.538)], "#e3412f"),
        ([(23.055, 84.513), (23.062, 84.515), (23.060, 84.522), (23.054, 84.520)], "#2a9d3c"),
    ]
    water = [
        ([(23.008, 84.534), (23.018, 84.537), (23.029, 84.536), (23.041, 84.542),
          (23.053, 84.539), (23.068, 84.545), (23.068, 84.548), (23.051, 84.542),
          (23.040, 84.545), (23.028, 84.539), (23.018, 84.540), (23.008, 84.537)], "#1f6fd1"),
    ]
    groundwater = [
        ([(23.008, 84.502), (23.040, 84.502), (23.040, 84.530), (23.008, 84.530)], "#f4d35e"),
        ([(23.008, 84.530), (23.040, 84.530), (23.040, 84.559), (23.008, 84.559)], "#7fb069"),
        ([(23.040, 84.502), (23.069, 84.502), (23.069, 84.559), (23.040, 84.559)], "#1b4965"),
    ]
    structures = [
        ([(23.024, 84.520), (23.034, 84.520), (23.034, 84.529), (23.024, 84.529)], "#f28c28"),
        ([(23.039, 84.537), (23.048, 84.537), (23.048, 84.545), (23.039, 84.545)], "#7b2cbf"),
        ([(23.050, 84.516), (23.058, 84.516), (23.058, 84.525), (23.050, 84.525)], "#1d7874"),
        ([(23.015, 84.545), (23.023, 84.545), (23.023, 84.552), (23.015, 84.552)], "#7cb518"),
    ]
    return {"crop": crop, "water": water, "groundwater": groundwater, "structures": structures}


def write_tiles():
    tile_layers = make_polygons()
    for zoom in ZOOMS:
        center_x, center_y = tile_xy(CENTER[0], CENTER[1], zoom)
        for x in range(max(0, int(center_x) - 1), min(2**zoom, int(center_x) + 2)):
            for y in range(max(0, int(center_y) - 1), min(2**zoom, int(center_y) + 2)):
                for layer, shapes in tile_layers.items():
                    save_layer_tile(layer, zoom, x, y, shapes)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for layer in ("crop", "water", "groundwater", "structures"):
        layer_folder = OUT / layer
        if layer_folder.exists():
            remove_generated_folder(layer_folder)
    write_tiles()
    villages = [
        {
            "name": "नमूना ग्राम (डेमो)",
            "village_name": "नमूना ग्राम",
            "village_name_en": "Sample Village",
            "village_name_hi": "नमूना ग्राम",
            "block": "SAMPLE BLOCK",
            "lgd_code": "SAMPLE",
            "latitude": CENTER[0],
            "longitude": CENTER[1],
            "cropland_ha": 42.0,
            "rabi_fallow_ha": 27.5,
            "double_crop_ha": 8.0,
            "solar_lift_command_ha": 6.0,
            "dug_well_ha": 3.5,
            "farm_pond_ha": 2.0,
            "check_dam_ha": 4.0,
            "sample": True,
        }
    ]
    (OUT / "villages.json").write_text(
        json.dumps(villages, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    village = villages[0]
    village_geometry = {
        "type": "Polygon",
        "coordinates": [[
            [84.522, 23.024], [84.550, 23.024], [84.550, 23.052],
            [84.522, 23.052], [84.522, 23.024],
        ]],
    }
    (OUT / "villages.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [{
                    "type": "Feature",
                    "geometry": village_geometry,
                    "properties": {
                        "village_name": village["village_name"],
                        "village_name_en": village["village_name_en"],
                        "village_name_hi": village["village_name_hi"],
                        "block": village["block"],
                        "lgd_code": village["lgd_code"],
                        "match_status": "sample",
                        "sample": True,
                    },
                }],
                "metadata": {"sample": True},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    candidates = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [84.541, 23.041]},
                "properties": {"type": "check_dam", "sample": True},
            },
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [84.526, 23.029]},
                "properties": {"type": "solar_lift_source", "sample": True},
            },
        ],
    }
    (OUT / "candidates.geojson").write_text(
        json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (OUT / "hex_summary.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": [[[84.523, 23.036], [84.528, 23.039],
                                             [84.528, 23.045], [84.523, 23.048],
                                             [84.518, 23.045], [84.518, 23.039],
                                             [84.523, 23.036]]],
                        },
                        "properties": {
                            "hex_id": "SAMPLE-0001",
                            "sample": True,
                            "cropland_ha": 9.0,
                            "rabi_fallow_ha": 6.5,
                            "double_crop_ha": 1.5,
                            "water_ha": 0.4,
                            "gw_class": 2,
                            "solar_lift_count": 1,
                            "check_dam_count": 1,
                            "dug_well_count": 1,
                            "farm_pond_count": 1,
                            "soil_texture": "loam",
                            "clay_pct": 24.0,
                            "sand_pct": 42.0,
                            "ph": 6.2,
                            "organic_carbon_gkg": 9.0,
                            "suitability": {
                                "kharif": {"paddy": 70.0, "maize": 82.0, "finger_millet": 76.0},
                                "rabi": {"mustard": 68.0, "wheat": 54.0, "vegetables": 80.0},
                            },
                        },
                    }
                ],
                "metadata": {"sample": True},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (OUT / "routes.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [{
                    "type": "Feature",
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [[84.526, 23.029], [84.529, 23.033], [84.532, 23.038]],
                    },
                    "properties": {
                        "route_id": "SAMPLE-R0001",
                        "source_type": "solar_lift_source",
                        "route_type": "pipeline (pumped)",
                        "length_m": 780.0,
                        "elevation_gain_m": 8.0,
                        "fallow_ha_served": 4.5,
                        "sample": True,
                    },
                }],
                "metadata": {"sample": True},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    if __package__:
        from scripts.fetch_market_data import update_market_files
    else:
        from fetch_market_data import update_market_files
    update_market_files([], sample_mode=True)
    print("Generated SAMPLE DATA in {}".format(OUT))


if __name__ == "__main__":
    main()
