# Gumla Jal-Krishi Atlas

A lightweight, static, Hindi-first map for Gumla district, Jharkhand. The live site uses public no-key services for OSM place names and buyers, Open-Meteo weather, SoilGrids soil values, JRC water history, and EOX Sentinel-2 imagery. It has no backend or database and can be hosted free on GitHub Pages.

**Live-data status:** The website does not load sample villages, sample prices, or sample model overlays. Model layers (rabi fallow, structures, routes, and crop suitability) are explicitly marked “Coming soon — needs model run.” OSM points are mapped places, not an official village directory or village-boundary dataset.

The checked-in village cache currently has 80 named OSM point locations. It came from the OSM map API fallback after Overpass returned HTTP 502; 75 unnamed place features were skipped. The fallback extracts point nodes; OSM places mapped only as ways/relations may be absent. OSM did not provide block tags for the cached places, so they appear under “Block not provided.” This is not a complete census village list. The live browser refreshes the cache from Overpass if it is more than 30 days old; if the request fails, it reports the failure and continues using its cached list. A successful browser refresh is kept in localStorage; a static GitHub Pages site cannot write the new cache back into the published JSON file.

Reports use a 5 km radius by default (10 km is selectable). Selecting a village uses its mapped OSM point as the radius center because official village boundary polygons are not available. Water occurrence tiles are the current 1984–2024 product, not 1984–2021. SoilGrids REST point requests may time out; the app then tries WMS GetFeatureInfo and labels that fallback. Open-Meteo, ISRIC SoilGrids, EC JRC/Google, EOX, and OpenStreetMap attributions and data dates are shown in the About panel.

## Folder structure

```text
GeoSafe/
├── data/
│   ├── manual/                      # LGD village list and editable crop rules
│   └── raw/                         # Earth Engine and boundary inputs
├── model/
│   ├── config.py                    # Shared district, CRS, inputs and outputs
│   ├── layers.py                    # Phase 1 schema and Earth Engine definitions
│   ├── phase2_layers.py             # Standalone Phase 2 preparation
│   └── requirements.txt
├── scripts/
│   ├── make_sample_data.py          # Creates fictional preview tiles and data
│   ├── fetch_osm_villages.py        # Builds the real OSM place-name cache
│   └── prepare_data.py              # Converts real exports to static web data
├── site/
│   ├── config.js                    # District, map center/zoom and data filenames
│   ├── index.html
│   ├── app.js
│   ├── style.css
│   └── data/                        # Generated tiles, GeoJSON and village JSON
└── gumla_jal_krishi_phase1.ipynb    # Keep the original notebook unchanged
```

## 1. Run the Earth Engine notebook

The Phase 1 notebook was not visible in this workspace when Phase 2 was implemented, so it was not changed and its classifier internals were not guessed. `model/config.py` and `model/layers.py` use the district, CRS, export names, class values, and data sources explicitly provided in the project brief. When the original notebook is available in this workspace, compare these shared definitions against its CONFIG and layer cells before treating the modules as a verified copy.

Open the notebook in Google Colab or Jupyter and run its cells with the configured Earth Engine account. Download the Phase 1 exports from Google Drive into `data/raw/`:

```text
data/raw/
├── gumla_crop_class.tif
├── gumla_perennial_water.tif
├── gumla_gw_potential.tif
├── gumla_suitability.tif
├── gumla_candidate_points.geojson
└── gumla_units_summary.csv       # Optional
```

These Phase 1 exports are still required by `scripts/prepare_data.py`. The Phase 2 analysis also requires the crop class, perennial water, groundwater class, structure suitability, and candidate points from Phase 1.

Candidate coordinates in standard GeoJSON (EPSG:4326) are kept in WGS84; coordinates outside longitude/latitude ranges are treated as EPSG:32645 unless the GeoJSON declares its CRS.

## 2. Phase 2 model data

Install the extra model dependencies once:

```powershell
python -m pip install -r model\requirements.txt
earthengine authenticate
```

Download the current **LGD Codes of Villages** list for **Jharkhand → Gumla** from <https://lgdirectory.gov.in/> and save the CSV as `data/manual/gumla_lgd_villages.csv`. The portal requires a CAPTCHA and does not provide a stable public CSV URL. Exact download steps and accepted columns are in [data/manual/README.md](./data/manual/README.md).

Queue SRTM slope/elevation, MERIT Hydro HAND/upstream area, OpenLandMap soil, ESA WorldCover, and 2001–2020 CHIRPS rainfall exports to Google Drive:

```powershell
python -m model.phase2_layers --export-ee
```

Download the queued files from the `GumlaJalKrishiPhase2` Drive folder into `data/raw/` using these names: `gumla_elevation.tif`, `gumla_slope.tif`, `gumla_hand.tif`, `gumla_upstream_area.tif`, `gumla_soil_texture.tif`, `gumla_clay_pct.tif`, `gumla_sand_pct.tif`, `gumla_organic_carbon.tif`, `gumla_ph.tif`, `gumla_rainfall_kharif.tif`, `gumla_rainfall_rabi.tif`, `gumla_rainfall_annual.tif`, and `gumla_worldcover.tif`. The script retrieves the Gumla ADM2 outline from geoBoundaries and village place points from OpenStreetMap/Overpass. If automatic lookup is unavailable, the error message identifies the input file to supply.

Build the village list and inspect the match report (including unmatched/ambiguous names):

```powershell
python -m model.phase2_layers --villages
```

Once all Phase 1 and Phase 2 rasters are in `data/raw/`, build the 500 m hex summary and candidate-to-fallow routes:

```powershell
python -m model.phase2_layers --analysis
```

Outputs are `site/data/villages.geojson`, `site/data/hex_summary.geojson`, and `site/data/routes.geojson`; match reports are under `data/reports/`. Routing uses NetworkX A* on a 90 m directed grid, with WorldCover forest, built-up and water cells blocked. Hex GeoJSON generation stops if the file exceeds 5 MB. No model outputs are fabricated when required inputs are absent.

`data/manual/crop_rules.csv` is the single source of thresholds and weights for 0–100 crop suitability scores. These are draft screening rules and must be reviewed by KVK Gumla before real scores are used. Scores are labelled suitability estimates, never probabilities.

Fetch currently mapped marketplaces, agricultural suppliers, and industrial sites from OpenStreetMap:

```powershell
python scripts\fetch_industries.py
```

The script writes `site/data/industries.geojson`, searches Gumla and a 50 km surrounding buffer, and records whether each result is within Gumla along with OSM attribution and retrieval time. It does not infer that every industrial site is a buyer; the output keeps a separate `buyer_candidate` flag. Overpass results reflect mapped features only, so missing businesses should be reported or added from a verified local source. OpenStreetMap data is available under the ODbL; retain the attribution in any publication.

After the village list and real OSM industries are ready, precompute road distances locally:

```powershell
python -m pip install -r model\requirements.txt
python scripts\compute_road_distances.py
```

The script refuses to run unless `DATA_MODE.villages` and `DATA_MODE.industries` are `real`. It downloads an OSM drive graph, computes routes locally with NetworkX, and writes LGD-keyed `site/data/road_distances.json` plus `road_distances_metadata.json`. It includes only routes up to 50 km and updates `site/config.js` with the road-data source, generation date, and file paths. Mandi distances are produced only when a real (non-sample) mandi record exactly matches a named OSM marketplace; unmatched mandi names are reported, not geocoded to guessed town centers. Travel times use OSMnx speed estimates and 5 km/h endpoint connectors. The browser uses only these static files; browser location coordinates are not sent to a routing service. This step has not been run while the village layer is sample or OSMnx is unavailable.

## 3. Install website data-preparation dependencies

Use Python 3.9 or newer. From the project folder, run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install rasterio numpy Pillow pyproj
```

On Windows, `rasterio` may need a compatible wheel. If pip cannot install it, use a Conda environment (`conda install -c conda-forge rasterio numpy pillow pyproj`) instead.

Convert the files in `data/raw/` into transparent XYZ PNG tiles in `site/data/` (zoom levels 9–14), reproject the candidate points to WGS84, and convert the summary CSV to JSON:

```powershell
python scripts/prepare_data.py
```

Run the preparation command again after replacing or updating the raw exports.

## 4. Preview the live-data site

```powershell
python -m http.server 8000 --directory site
```

Open [http://localhost:8000](http://localhost:8000) in a browser. Keep the terminal window open while previewing. Stop the server with `Ctrl+C`. An internet connection is required for public basemaps and live services. Browser location requires localhost or HTTPS.

The browser starts from `site/data/villages_osm.json`; it does not fetch or display `villages.json`, `villages.geojson`, the old sample raster tiles, sample market-price JSON, or model output files. Do not run `scripts/make_sample_data.py` for the live-data preview.

### Village and area reports

The village picker is searchable in Hindi or English. It groups by a block only where OSM has an explicit block tag; the current cache does not include block tags. Choosing a village centers the report circle on its OSM point. The browser also supports map-tap location and browser geolocation, with a 5 km or 10 km report radius.

Each area report includes the 7-day Open-Meteo forecast (rainfall, min/max temperature, ET0, and daily mean soil moisture), an irrigation hint comparing total forecast rain and ET0, a SoilGrids point summary, a JRC water-history map layer, OSM places in the radius, and nearby buyer candidates. Turf.js computes the radius filters in the browser. The JRC styled XYZ tiles do not provide a reliable numeric area percentage; the report says this rather than inventing one. Soil texture is only a rough estimate from clay and sand, not a USDA classification or a field test.

The nearby buyer query asks Overpass for marketplaces, wholesale/produce shops, mills, cold storage, warehouses, FPO-related offices, and support offices. When Overpass is unavailable, the app uses only explicitly tagged buyer candidates from the dated `industries.geojson` snapshot and manually entered records. These may be incomplete; listed businesses are not verified as active buyers. Add verified entries to `site/data/buyers_manual.csv` using its header row. Supported `category` values are `marketplace`, `produce_buyer`, `warehouse`, `mill`, `cold_storage`, `fpo`, `office`, and `other`; coordinates must be decimal latitude/longitude. The site sends the selected map center and radius to Overpass to retrieve nearby public OSM features; it does not send location data to Open-Meteo or SoilGrids unless the corresponding weather/soil request is made for that selected point.

Use **Print report** and choose **Save as PDF** in the browser's print dialog. The print view includes the selected area report and current map.

To refresh the build-time OSM village cache, install the model Python dependencies if needed and run:

```powershell
python -m pip install -r model\requirements.txt
python scripts\fetch_osm_villages.py
```

The script writes `site/data/villages_osm.json`, tries Overpass first, and uses the district boundary plus small OSM map-API requests if Overpass is unavailable. It prints the number of named locations and unnamed places skipped.

### Optional mandi data fetcher (not shown in the live site)

The legacy market-data fetcher can retrieve Agmarknet prices through the data.gov.in API, but the live website currently does not display market-price data. To request Agmarknet's current daily mandi prices:

1. Register for a free API key at <https://www.data.gov.in/>.
2. Copy the ignored local key template and edit it:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   Set `DATA_GOV_IN_API_KEY=your_key` in `.env`. Never commit or publish `.env`; it is excluded by `.gitignore`.
3. Run the fetcher from the project folder:

   ```powershell
   python scripts/fetch_market_data.py
   ```

The configured search areas are in `site/config.js`. The fetcher appends and de-duplicates records in `site/data/market/prices.json`, updates `latest.json` and `metadata.json`, and uses the API key only during this local fetch. Commit/publish the generated JSON files—not the key—if the public site should display refreshed data. Without a key, it writes clearly marked fictional sample prices for preview. Confirm the sample badge is absent before using the market report for real decisions. Prices are fetched from Agmarknet; no eNAM feed has been integrated. The eNAM trade-data page checked during implementation returned 404, and a stable public eNAM API could not be verified, so the site does not scrape it.

Chart.js is loaded from a CDN only when the Market tab is opened. Price trend and latest-price comparisons use the locally published JSON. Seasonal patterns are withheld until at least 12 distinct months are present. The “best market after transport” calculation stays disabled unless verified per-area road distances are supplied as `market/road_distances.json` (set `files.marketRoadDistances` in `site/config.js`) and a transport cost in rupees per kilometre per quintal is set as `marketTransportCostPerKmPerQuintal`. Straight-line distances are not substituted for road distances.

## 5. Configure another district

Edit `site/config.js` to change the district name, map center and zoom, data path, or generated filenames. The UI starts in Hindi; use the language button to switch to English. Replace the Google Forms placeholder URL in this config with the feedback form URL before publishing.

## 6. Publish on GitHub Pages

Push the project to a GitHub repository on the `main` or `master` branch. In **Settings → Pages**, set the source to **GitHub Actions**. The included `.github/workflows/deploy.yml` publishes the `site/` folder after each push (or from the Actions tab with **Run workflow**). Do not publish the large raw GeoTIFF files; only publish `site/` and the scripts.
