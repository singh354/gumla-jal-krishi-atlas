# Manual model inputs

## Gumla village register

Download the current **LGD Codes of Villages** list from the Ministry of Panchayati Raj Local Government Directory:

1. Open <https://lgdirectory.gov.in/>.
2. Choose **LGD Codes of Villages**.
3. Use **Search By Hierarchy** and select **Jharkhand → Gumla**.
4. Complete the portal's CAPTCHA and export/download the results as CSV.
5. Save the file as `data/manual/gumla_lgd_villages.csv`. It must include the English village name, LGD village code, and development block. Hindi village names are optional.

The expected column names are shown in the header-only `gumla_lgd_villages.csv` template. Common LGD column-heading variants are accepted.

The current official portal exposes a CAPTCHA-protected listing, not a stable public CSV URL, so this file must be downloaded manually. Do not copy a manually typed village list into the template.

The script downloads Gumla's ADM2 outline from the geoBoundaries API and queries OpenStreetMap/Overpass for `place=village` and `place=hamlet` points within the outline. If a location cannot be matched uniquely, the output geometry remains null and the unmatched report names the village, block, LGD code, and reason.

Optional higher-quality village polygons may be supplied as WGS84 GeoJSON at `data/raw/gumla_village_boundaries.geojson`. Include `village_name` or `name`, and preferably `lgd_code`, in each feature's properties. A unique code/name match takes precedence over an OSM point.

## Crop rules

`crop_rules.csv` contains the complete editable rule table used for suitability scores. Its threshold values are draft screening assumptions, not locally validated recommendations. Have KVK Gumla review the rows and their comments before publishing any real model scores.
