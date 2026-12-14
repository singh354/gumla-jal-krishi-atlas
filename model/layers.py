"""Phase 1 layer schema and verified Earth Engine source definitions.

The notebook requested by the user was unavailable. Phase 1 class values below
come only from the user's project brief; unprovided classifier internals are
intentionally not reconstructed here.
"""

from model.config import (
    CLIMATOLOGY_END,
    CLIMATOLOGY_START,
    CLIMATOLOGY_YEARS,
    EE_DATASETS,
    PHASE1_EXPORTS,
    PHASE2_EXPORTS,
)


PHASE1_LAYERS = {
    "cropland": {
        "file": PHASE1_EXPORTS["crop_class"],
        "kind": "derived_mask",
        "source_classes": (1, 2, 3),
        "description": "All crop-class pixels, values 1, 2, or 3.",
    },
    "rabi_fallow": {
        "file": PHASE1_EXPORTS["crop_class"],
        "kind": "class_mask",
        "class_value": 1,
        "description": "Rabi-fallow pixels in gumla_crop_class.tif.",
    },
    "double_cropped": {
        "file": PHASE1_EXPORTS["crop_class"],
        "kind": "class_mask",
        "class_value": 2,
        "description": "Double-cropped pixels in gumla_crop_class.tif.",
    },
    "other_cropland": {
        "file": PHASE1_EXPORTS["crop_class"],
        "kind": "class_mask",
        "class_value": 3,
        "description": "Other cropland pixels in gumla_crop_class.tif.",
    },
    "perennial_water": {
        "file": PHASE1_EXPORTS["perennial_water"],
        "kind": "class_mask",
        "class_value": 1,
        "description": "Dry-season water pixels.",
    },
    "slope": {
        "file": PHASE2_EXPORTS["slope"],
        "kind": "continuous",
        "source": EE_DATASETS["srtm"],
        "band": "elevation",
        "derived_with": "ee.Terrain.slope",
        "units": "degrees",
    },
    "elevation": {
        "file": PHASE2_EXPORTS["elevation"],
        "kind": "continuous",
        "source": EE_DATASETS["srtm"],
        "band": "elevation",
        "units": "m",
    },
    "hand": {
        "file": PHASE2_EXPORTS["hand"],
        "kind": "continuous",
        "source": EE_DATASETS["merit_hydro"],
        "band": "hnd",
        "units": "m",
    },
    "upstream_area": {
        "file": PHASE2_EXPORTS["upstream_area"],
        "kind": "continuous",
        "source": EE_DATASETS["merit_hydro"],
        "band": "upa",
        "units": "km2",
    },
    "groundwater_class": {
        "file": PHASE1_EXPORTS["groundwater_class"],
        "kind": "categorical",
        "classes": {1: "low", 2: "moderate", 3: "high"},
    },
    "structure_suitability": {
        "file": PHASE1_EXPORTS["structure_suitability"],
        "kind": "categorical",
        "classes": {
            1: "solar_lift_command_area",
            2: "check_dam_site",
            3: "dug_well",
            4: "farm_pond",
        },
    },
}

SOIL_LAYERS = {
    "soil_texture": {"dataset": EE_DATASETS["soil_texture"], "band": "b0", "scale": 1},
    "clay_pct": {"dataset": EE_DATASETS["clay_pct"], "band": "b0", "scale": 1},
    "sand_pct": {"dataset": EE_DATASETS["sand_pct"], "band": "b0", "scale": 1},
    "organic_carbon": {
        "dataset": EE_DATASETS["organic_carbon"],
        "band": "b0",
        "scale": 5,
        "units": "g/kg",
    },
    "ph": {"dataset": EE_DATASETS["ph"], "band": "b0", "scale": 10, "units": "pH"},
}


def build_earth_engine_images(ee):
    """Return additional EE images; caller initializes/authenticates Earth Engine."""
    srtm = ee.Image(EE_DATASETS["srtm"]).select("elevation")
    merit = ee.Image(EE_DATASETS["merit_hydro"])
    worldcover = ee.ImageCollection(EE_DATASETS["worldcover"]).first().select("Map")
    chirps = ee.ImageCollection(EE_DATASETS["chirps_daily"]).filterDate(
        CLIMATOLOGY_START, CLIMATOLOGY_END
    )

    images = {
        "slope": ee.Terrain.slope(srtm).rename("slope"),
        "elevation": srtm.rename("elevation"),
        "hand": merit.select("hnd").rename("hand"),
        "upstream_area": merit.select("upa").rename("upstream_area"),
        "worldcover": worldcover.rename("worldcover"),
        "rainfall_kharif": (
            chirps.filter(ee.Filter.calendarRange(6, 10, "month"))
            .sum()
            .divide(CLIMATOLOGY_YEARS)
            .rename("rainfall_kharif_mm")
        ),
        "rainfall_rabi": (
            chirps.filter(ee.Filter.calendarRange(11, 2, "month"))
            .sum()
            .divide(CLIMATOLOGY_YEARS)
            .rename("rainfall_rabi_mm")
        ),
        "rainfall_annual": (
            chirps.sum().divide(CLIMATOLOGY_YEARS).rename("rainfall_annual_mm")
        ),
    }

    for name, definition in SOIL_LAYERS.items():
        image = ee.Image(definition["dataset"]).select(definition["band"])
        if definition["scale"] != 1:
            image = image.multiply(definition["scale"])
        images[name] = image.rename(name)
    return images
