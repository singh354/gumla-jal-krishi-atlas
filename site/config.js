window.ATLAS_CONFIG = {
  district: { en: "Gumla", hi: "गुमला" },
  center: [23.04, 84.54],
  zoom: 10,
  minZoom: 8,
  maxZoom: 18,
  dataPath: "data",
  cacheMaxAgeDays: 30,
  locationRadiusKm: 5,
  DATA_MODE: {
    "crop": "coming_soon",
    "water": "coming_soon",
    "groundwater": "coming_soon",
    "structures": "coming_soon",
    "candidates": "coming_soon",
    "villages": "coming_soon",
    "osmVillages": "real",
    "hexSummary": "coming_soon",
    "routes": "coming_soon",
    "market": "coming_soon",
    "industries": "real",
    "roads": "coming_soon"
  },
  DATA_PROVENANCE: {
    "osmVillages": {
      "asOf": "2026-12-14",
      "source": {
        "en": "OpenStreetMap API map endpoint (Overpass fallback), ODbL",
        "hi": "OpenStreetMap API map endpoint (Overpass fallback), ODbL"
      }
    },
    "industries": {
      "asOf": "2026-12-14",
      "source": {
        "en": "OpenStreetMap snapshot; fallback only, not live",
        "hi": "OpenStreetMap संग्रह; केवल वैकल्पिक, लाइव नहीं"
      }
    }
  },
  files: {
    villages: "villages_osm.json",
    villagesGeoJSON: "villages.geojson",
    buyersSnapshot: "industries.geojson",
    manualBuyers: "buyers_manual.csv",
    crop: "crop/{z}/{x}/{y}.png",
    water: "water/{z}/{x}/{y}.png",
    groundwater: "groundwater/{z}/{x}/{y}.png",
    structures: "structures/{z}/{x}/{y}.png",
    candidates: "candidates.geojson",
    industries: "industries.geojson",
    hexSummary: "hex_summary.geojson",
    routes: "routes.geojson",
    marketPrices: "market/prices.json",
    marketLatest: "market/latest.json",
    marketMetadata: "market/metadata.json",
    roadDistances: null,
    roadDistanceMetadata: null
  },
  "marketAreas": [
    {"state":"Jharkhand","district":"Gumla"},
    {"state":"Jharkhand","district":"Ranchi"},
    {"state":"Jharkhand","district":"Lohardaga"},
    {"state":"Jharkhand","district":"Simdega"},
    {"state":"Jharkhand","district":"Khunti"},
    {"state":"Jharkhand","district":"Latehar"},
    {"state":"Chhattisgarh","district":"Jashpur"},
    {"state":"Chhattisgarh","district":"Surguja"},
    {"state":"Chhattisgarh","district":"Raigarh"},
    {"state":"Odisha","district":"Sundargarh"},
    {"state":"Odisha","district":"Jharsuguda"}
  ],
  marketTransportCostPerKmPerQuintal: null,
  marketSeasonalMonthsRequired: 12,
  marketRisingPercentThreshold: 5,
  marketHighPercentileThreshold: 75,
  marketHighStreakMonths: 3,
  services: {
    overpass: "https://overpass-api.de/api/interpreter",
    openMeteo: "https://api.open-meteo.com/v1/forecast",
    jrcOccurrence: "https://storage.googleapis.com/water-world/tiles2024/occurrence/{z}/{x}/{y}.png",
    soilRest: "https://rest.isric.org/soilgrids/v2.0/properties/query",
    soilWms: "https://maps.isric.org/mapserv",
    eoxWmts: "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg"
  },
  feedbackUrl: "https://docs.google.com/forms/d/e/REPLACE_WITH_YOUR_FORM_ID/viewform"
};
