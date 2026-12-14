"""Shared fallback configuration derived from the project brief.

The Phase 1 notebook was not present in the workspace when this module was
created, so values here are limited to those explicitly supplied by the user.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DISTRICT_NAME = "Gumla"
STATE_NAME = "Jharkhand"
DISTRICT_NAME_HI = "गुमला"
CENTER_LATLON = (23.04, 84.54)
PROJECT_CRS = "EPSG:32645"
WEB_CRS = "EPSG:4326"
ANALYSIS_RESOLUTION_M = 90
HEX_EDGE_M = 500
MAX_ROUTE_TO_FALLOW_M = 2000
MAX_HEX_GEOJSON_BYTES = 5 * 1024 * 1024
CLIMATOLOGY_START = "2001-01-01"
CLIMATOLOGY_END = "2021-01-01"
CLIMATOLOGY_YEARS = 20
EE_EXPORT_FOLDER = "GumlaJalKrishiPhase2"

RAW_DIR = ROOT / "data" / "raw"
MANUAL_DIR = ROOT / "data" / "manual"
REPORT_DIR = ROOT / "data" / "reports"
SITE_DATA_DIR = ROOT / "site" / "data"

PHASE1_EXPORTS = {
    "crop_class": "gumla_crop_class.tif",
    "perennial_water": "gumla_perennial_water.tif",
    "groundwater_class": "gumla_gw_potential.tif",
    "structure_suitability": "gumla_suitability.tif",
    "candidate_points": "gumla_candidate_points.geojson",
    "village_summary": "gumla_units_summary.csv",
}

PHASE2_EXPORTS = {
    "elevation": "gumla_elevation.tif",
    "slope": "gumla_slope.tif",
    "hand": "gumla_hand.tif",
    "upstream_area": "gumla_upstream_area.tif",
    "soil_texture": "gumla_soil_texture.tif",
    "clay_pct": "gumla_clay_pct.tif",
    "sand_pct": "gumla_sand_pct.tif",
    "organic_carbon": "gumla_organic_carbon.tif",
    "ph": "gumla_ph.tif",
    "rainfall_kharif": "gumla_rainfall_kharif.tif",
    "rainfall_rabi": "gumla_rainfall_rabi.tif",
    "rainfall_annual": "gumla_rainfall_annual.tif",
    "worldcover": "gumla_worldcover.tif",
}

VILLAGE_DIRECTORY_CSV = MANUAL_DIR / "gumla_lgd_villages.csv"
VILLAGE_BOUNDARIES = RAW_DIR / "gumla_village_boundaries.geojson"
DISTRICT_BOUNDARY = RAW_DIR / "gumla_district_boundary.geojson"
VILLAGE_OUTPUT = SITE_DATA_DIR / "villages.geojson"
VILLAGE_MATCH_REPORT = REPORT_DIR / "village_location_match_report.txt"
CROP_RULES_CSV = MANUAL_DIR / "crop_rules.csv"
HEX_OUTPUT = SITE_DATA_DIR / "hex_summary.geojson"
ROUTE_OUTPUT = SITE_DATA_DIR / "routes.geojson"
ROUTE_REPORT = REPORT_DIR / "unroutable_candidates.csv"

EE_DATASETS = {
    "srtm": "USGS/SRTMGL1_003",
    "merit_hydro": "MERIT/Hydro/v1_0_1",
    "worldcover": "ESA/WorldCover/v200",
    "chirps_daily": "UCSB-CHG/CHIRPS/DAILY",
    "soil_texture": "OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02",
    "clay_pct": "OpenLandMap/SOL/SOL_CLAY-WFRACTION_USDA-3A1A1A_M/v02",
    "sand_pct": "OpenLandMap/SOL/SOL_SAND-WFRACTION_USDA-3A1A1A_M/v02",
    "organic_carbon": "OpenLandMap/SOL/SOL_ORGANIC-CARBON_USDA-6A1C_M/v02",
    "ph": "OpenLandMap/SOL/SOL_PH-H2O_USDA-4C1A2A_M/v02",
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSM_USER_AGENT = "GumlaJalKrishiAtlas/1.0 (public static map data preparation)"

TEXTURE_NAMES = {
    1: "clay",
    2: "silty clay",
    3: "sandy clay",
    4: "clay loam",
    5: "silty clay loam",
    6: "sandy clay loam",
    7: "loam",
    8: "silt loam",
    9: "sandy loam",
    10: "silt",
    11: "loamy sand",
    12: "sand",
}

WORLD_COVER_BARRIERS = (10, 50, 80, 90)
ROUTE_UPHILL_COST_PER_M = 5.0
ROUTE_MAX_DETOUR_M = 1000
ROUTE_LANDCOVER_FACTORS = {
    20: 1.5,
    30: 1.2,
    40: 1.0,
    60: 1.4,
    95: 1.6,
}
