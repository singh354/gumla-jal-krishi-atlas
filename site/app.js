(() => {
  "use strict";

  const config = window.ATLAS_CONFIG;
  const translations = {
    hi: {
      pageTitle: "गुमला जल-कृषि एटलस",
      metaDescription: "गुमला जल-कृषि एटलस — गांवों, मौसम, मिट्टी और पानी की जानकारी।",
      brand: "गुमला जल-कृषि एटलस", liveSources: "लाइव सार्वजनिक डेटा", languageButton: "English",
      eyebrow: "गांव के लिए पानी और खेती की जानकारी", heading: "गुमला का जल-कृषि एटलस",
      intro: "गांव चुनें या नक्शे पर टैप करें। मौसम, मिट्टी और आसपास की सुविधाएं देखें।",
      noModelData: "मॉडल मानचित्र अभी उपलब्ध नहीं हैं — कोई नमूना आंकड़ा नहीं दिखाया जा रहा है।",
      mapTools: "नक्शा खोज और स्थान उपकरण", searchLabel: "गांव खोजें", searchPlaceholder: "गांव का नाम खोजें",
      villageList: "गांवों की सूची खोलें", searchButton: "खोजें", locate: "मेरी जगह", radiusLabel: "दायरा",
      print: "रिपोर्ट प्रिंट करें", mapSection: "नक्शा और क्षेत्र रिपोर्ट", mapAria: "इंटरैक्टिव नक्शा",
      layersHeading: "नक्शे की परतें", waterHistory: "जल इतिहास (1984–2024)", villagePoints: "OSM गांव / बस्तियां",
      buyerPoints: "आसपास के खरीदार", soilMapLayers: "मिट्टी की नक्शा परतें", soilMapOff: "बंद",
      clay: "चिकनी मिट्टी (%)", sand: "रेत (%)", ph: "pH", basemapHeading: "पृष्ठभूमि",
      streetMap: "सड़क नक्शा", satelliteMap: "उपग्रह चित्र", sentinelMap: "Sentinel-2",
      waterLegendTitle: "JRC: 1984–2024 में पानी दिखने का समय", waterLegendNote: "पारदर्शी क्षेत्र का अर्थ शून्य नहीं; टाइल में डेटा/रंग उपलब्ध न हो सकता है।",
      reportTitle: "क्षेत्र रिपोर्ट", reportEmpty: "रिपोर्ट शुरू करने के लिए गांव चुनें, स्थान साझा करें या नक्शे पर टैप करें।",
      aboutTitle: "स्रोत और सावधानियां", aboutWhat: "यह एटलस सार्वजनिक मानचित्र और मौसम/मिट्टी सेवाओं को दिखाता है। कृषि मॉडल की परतें अभी उपलब्ध नहीं हैं।",
      warning: "मॉडल अनुमान निर्माण की अनुमति नहीं हैं। किसी भी काम से पहले जमीन पर जांच और ग्राम सभा की सहमति लें।",
      feedback: "गलत मानचित्र जानकारी बताएं", footer: "गुमला जल-कृषि एटलस · स्थानीय ज्ञान सबसे महत्वपूर्ण है।",
      blockUnknown: "ब्लॉक नहीं दिया गया", noVillages: "गांवों के नाम नहीं मिले।", villageCount: "OSM स्थान मिले",
      locationSet: "स्थान चुना गया", radiusAround: "दायरे में", villages: "गांव/बस्तियां", fromVillage: "चुना गया OSM स्थान",
      reportTabOverview: "क्षेत्र", reportTabWeather: "मौसम", reportTabSoil: "मिट्टी", reportTabWater: "पानी",
      reportTabBuyers: "खरीदार", reportTabModels: "मॉडल परतें", loading: "लोड हो रहा है…",
      weatherTitle: "अगले 7 दिन", rain: "बारिश", tempMax: "अधिकतम तापमान", tempMin: "न्यूनतम तापमान",
      evap: "संभावित वाष्पोत्सर्जन", soilMoisture: "मिट्टी की नमी", irrigationHint: "सिंचाई संकेत",
      rainVsEt: "पूर्वानुमान बारिश और संभावित वाष्पोत्सर्जन", moistureUnavailable: "मिट्टी की नमी का पूर्वानुमान उपलब्ध नहीं",
      soilTitle: "ऊपरी मिट्टी (0–5 सेमी)", soilTexture: "अनुमानित बनावट", organicUnavailable: "इस लाइव सेवा से जैविक कार्बन उपलब्ध नहीं",
      soilSourceRest: "SoilGrids REST बिंदु क्वेरी", soilSourceWms: "SoilGrids WMS GetFeatureInfo बैकअप",
      soilUnavailable: "इस स्थान के लिए SoilGrids मान नहीं मिले। नक्शे की मिट्टी परत चालू करके देखें।",
      soilTextureNote: "बनावट केवल मिट्टी और रेत के अनुपात से मोटे तौर पर अनुमानित है; यह खेत की जांच का विकल्प नहीं।",
      waterTitle: "जल इतिहास", waterSummaryUnavailable: "इस रंगीन XYZ टाइल से क्षेत्र का विश्वसनीय प्रतिशत निकालना संभव नहीं; परत नक्शे पर दृश्य संकेत देती है।",
      waterPeriod: "JRC Global Surface Water occurrence: 1984–2024", waterNoData: "पारदर्शी टाइल को शून्य जल-उपस्थिति न समझें।",
      buyersTitle: "दायरे में सुविधाएं", buyersLive: "लाइव OpenStreetMap खोज", buyersSnapshot: "स्थानीय OSM संग्रह (पुराना; लाइव नहीं)",
      buyersUnavailable: "लाइव खरीदार खोज उपलब्ध नहीं; संग्रहित और हाथ से जोड़े गए रिकॉर्ड दिखाए जा रहे हैं।",
      noBuyers: "इस दायरे में कोई मिलान की गई सुविधा नहीं मिली। OSM में जानकारी अधूरी हो सकती है।",
      buyerDirections: "दिशा देखें", buyerCategory_marketplace: "बाजार", buyerCategory_produce_buyer: "उपज खरीदार/दुकान",
      buyerCategory_warehouse: "गोदाम", buyerCategory_mill: "मिल", buyerCategory_cold_storage: "शीत भंडार",
      buyerCategory_fpo: "किसान उत्पादक संगठन", buyerCategory_office: "कृषि/सहायता कार्यालय", buyerCategory_other: "व्यवसाय",
      buyerNote: "ये OSM में दर्ज संभावित सुविधाएं हैं; खुला होना, खरीदना या संपर्क विवरण सत्यापित नहीं है।",
      modelsTitle: "कृषि मॉडल — अभी उपलब्ध नहीं", modelsComing: "जल्द उपलब्ध — मॉडल रन और सत्यापन आवश्यक",
      model_rabi: "रबी परती", model_ponds: "खेत तालाब", model_checkdams: "चेक डैम", model_routes: "नहर / पाइपलाइन",
      model_crops: "फसल उपयुक्तता", areaTitle: "चुना गया क्षेत्र", areaRadius: "रिपोर्ट त्रिज्या",
      areaCenter: "केंद्र", weatherFailed: "मौसम डेटा लोड नहीं हुआ। नेटवर्क उपलब्ध होने पर फिर प्रयास करें।",
      soilFailed: "मिट्टी डेटा क्वेरी नहीं हो सकी।", buyerFailed: "खरीदार डेटा पढ़ने में त्रुटि हुई।",
      villageRefresh: "गांव सूची पुरानी थी; लाइव OSM अपडेट नहीं मिल सका, इसलिए स्थानीय कैश दिखाया जा रहा है।",
      villageRefreshOk: "गांव सूची OpenStreetMap से अपडेट की गई।", cacheFresh: "OSM गांव सूची कैश",
      radiusPointNote: "गांव-चयन रिपोर्ट उस OSM स्थान-बिंदु के चारों ओर चुने गए दायरे पर आधारित है; गांव की सीमाएं उपलब्ध नहीं हैं।",
      moreNearby: "और सुविधाएं",
      unnamedSkipped: "बिना नाम वाले स्थान छोड़े गए",
      manualBuyerCsv: "हाथ से सत्यापित खरीदार CSV खोलें",
      osmAttribution: "© OpenStreetMap योगदानकर्ता, ODbL", openMeteoAttribution: "मौसम: Open-Meteo",
      soilAttribution: "मिट्टी: ISRIC SoilGrids (CC BY 4.0)", jrcAttribution: "जल इतिहास: EC JRC / Google",
      eoxAttribution: "Sentinel-2: EOX; CC BY-NC-SA 4.0, गैर-व्यावसायिक उपयोग",
      osmSnapAttribution: "OSM संग्रह डेटा", dataAsOf: "डेटा की स्थिति", printTitle: "गुमला जल-कृषि एटलस — क्षेत्र रिपोर्ट",
      clickMap: "स्थान तय करने के लिए नक्शे पर टैप करें।", geolocationDenied: "स्थान अनुमति नहीं मिली। रिपोर्ट के लिए नक्शे पर टैप करें।",
      directionTitle: "Google Maps में दिशा", soilChartClay: "चिकनी मिट्टी", soilChartSand: "रेत",
      soilChartSilt: "अनुमानित गाद", noSearchResults: "कोई मिलान नहीं", selectVillage: "एक स्थान चुनें",
      sampleNotUsed: "नमूना डेटा बंद है।", fetchError: "डेटा अनुरोध विफल", liveData: "लाइव डेटा",
      latest: "नवीनतम", day: "दिन", unitMm: "मिमी", unitC: "°C", unitPercent: "%", sourceInfo: "डेटा स्रोत"
    },
    en: {
      pageTitle: "Gumla Jal-Krishi Atlas",
      metaDescription: "Gumla water and farming atlas with village, weather, soil and water information.",
      brand: "Gumla Jal-Krishi Atlas", liveSources: "Live public data", languageButton: "हिन्दी",
      eyebrow: "Water and farming information for villages", heading: "Gumla Water & Farming Atlas",
      intro: "Choose a village or tap the map to see weather, soil and nearby services.",
      noModelData: "Model maps are not available yet — no sample figures are shown.",
      mapTools: "Map search and location tools", searchLabel: "Find a village", searchPlaceholder: "Search village name",
      villageList: "Open village list", searchButton: "Find", locate: "Use my location", radiusLabel: "Radius",
      print: "Print report", mapSection: "Map and area report", mapAria: "Interactive map",
      layersHeading: "Map layers", waterHistory: "Water history (1984–2024)", villagePoints: "OSM villages / settlements",
      buyerPoints: "Nearby buyers", soilMapLayers: "Soil map layers", soilMapOff: "Off",
      clay: "Clay (%)", sand: "Sand (%)", ph: "pH", basemapHeading: "Basemap",
      streetMap: "Street map", satelliteMap: "Satellite", sentinelMap: "Sentinel-2",
      waterLegendTitle: "JRC: water occurrence during 1984–2024", waterLegendNote: "Transparent areas do not mean zero; a tile may have no data or rendered color.",
      reportTitle: "Area report", reportEmpty: "Choose a village, share your location, or tap the map to start a report.",
      aboutTitle: "Sources and cautions", aboutWhat: "This atlas displays public map, weather and soil services. Agricultural model layers are not available yet.",
      warning: "Model estimates are not construction approval. Ground-check any proposal and consult the gram sabha first.",
      feedback: "Report incorrect map information", footer: "Gumla Jal-Krishi Atlas · Local knowledge matters most.",
      blockUnknown: "Block not provided", noVillages: "No village names found.", villageCount: "OSM places found",
      locationSet: "Selected location", radiusAround: "Within radius", villages: "villages/settlements", fromVillage: "Selected OSM place",
      reportTabOverview: "Area", reportTabWeather: "Weather", reportTabSoil: "Soil", reportTabWater: "Water",
      reportTabBuyers: "Buyers", reportTabModels: "Model layers", loading: "Loading…",
      weatherTitle: "Next 7 days", rain: "Rainfall", tempMax: "Maximum temperature", tempMin: "Minimum temperature",
      evap: "Potential evapotranspiration", soilMoisture: "Soil moisture", irrigationHint: "Irrigation hint",
      rainVsEt: "Forecast rainfall vs potential evapotranspiration", moistureUnavailable: "Soil-moisture forecast unavailable",
      soilTitle: "Topsoil (0–5 cm)", soilTexture: "Estimated texture", organicUnavailable: "Organic carbon is not available from this live service",
      soilSourceRest: "SoilGrids REST point query", soilSourceWms: "SoilGrids WMS GetFeatureInfo fallback",
      soilUnavailable: "No SoilGrids values were returned for this location. Try enabling a soil map layer.",
      soilTextureNote: "Texture is a rough estimate from clay and sand only; it is not a substitute for field testing.",
      waterTitle: "Water history", waterSummaryUnavailable: "A reliable area percentage cannot be derived from this styled XYZ tile; the map layer is a visual indicator.",
      waterPeriod: "JRC Global Surface Water occurrence: 1984–2024", waterNoData: "Do not interpret a transparent tile as zero water occurrence.",
      buyersTitle: "Facilities within radius", buyersLive: "Live OpenStreetMap query", buyersSnapshot: "Local OSM snapshot (dated; not live)",
      buyersUnavailable: "Live buyer search is unavailable; showing cached and manually added records.",
      noBuyers: "No matching facilities found within this radius. OSM coverage may be incomplete.",
      buyerDirections: "Directions", buyerCategory_marketplace: "Marketplace", buyerCategory_produce_buyer: "Produce buyer / shop",
      buyerCategory_warehouse: "Warehouse", buyerCategory_mill: "Mill", buyerCategory_cold_storage: "Cold storage",
      buyerCategory_fpo: "Farmer producer organisation", buyerCategory_office: "Agriculture / support office",
      buyerCategory_other: "Business", buyerNote: "These are possible facilities recorded in OSM; operation, purchasing and contact details are not verified.",
      modelsTitle: "Agricultural models — not available yet", modelsComing: "Coming soon — model run and validation required",
      model_rabi: "Rabi fallow", model_ponds: "Farm ponds", model_checkdams: "Check dams",
      model_routes: "Canals / pipelines", model_crops: "Crop suitability",
      areaTitle: "Selected area", areaRadius: "Report radius", areaCenter: "Center",
      weatherFailed: "Weather data could not be loaded. Try again when a network is available.",
      soilFailed: "Soil data could not be queried.", buyerFailed: "There was an error reading buyer data.",
      villageRefresh: "The village cache was stale; the live OSM update failed, so the local cache is shown.",
      villageRefreshOk: "The village list was refreshed from OpenStreetMap.", cacheFresh: "OSM village cache",
      radiusPointNote: "Village selection uses the chosen radius around its mapped OSM point; village boundary polygons are not available.",
      moreNearby: "more nearby facilities",
      unnamedSkipped: "unnamed places skipped",
      manualBuyerCsv: "Open the manual buyers CSV",
      osmAttribution: "© OpenStreetMap contributors, ODbL", openMeteoAttribution: "Weather: Open-Meteo",
      soilAttribution: "Soil: ISRIC SoilGrids (CC BY 4.0)", jrcAttribution: "Water history: EC JRC / Google",
      eoxAttribution: "Sentinel-2: EOX; CC BY-NC-SA 4.0, non-commercial use",
      osmSnapAttribution: "OSM snapshot", dataAsOf: "Data as of", printTitle: "Gumla Jal-Krishi Atlas — Area report",
      clickMap: "Tap the map to set a report location.", geolocationDenied: "Location permission was not granted. Tap the map to set a report location.",
      directionTitle: "Directions in Google Maps", soilChartClay: "Clay", soilChartSand: "Sand",
      soilChartSilt: "Estimated silt", noSearchResults: "No matches", selectVillage: "Select a place",
      sampleNotUsed: "Sample data is disabled.", fetchError: "Data request failed", liveData: "Live data",
      latest: "Latest", day: "Day", unitMm: "mm", unitC: "°C", unitPercent: "%", sourceInfo: "Data sources"
    }
  };
  let language = "hi";
  let map;
  let villageFeatures = [];
  let villageLayer;
  let buyerLayer;
  let areaCircle;
  let selectedArea = null;
  let weatherData = null;
  let soilData = null;
  let buyerData = [];
  let buyerSource = "";
  let buyerLiveFailed = false;
  let buyerSnapshotRetrievedAt = "";
  let villageMetadata = null;
  let villageRefreshFailed = false;
  let villageRefreshSucceeded = false;
  let weatherError = false;
  let soilError = false;
  let buyerError = false;
  let buyerLoaded = false;
  let buyerGeneration = 0;
  let buyerController = null;
  let selectionGeneration = 0;
  let activeTab = "overview";
  let statusRenderer = () => "";
  let statusIsError = false;
  let marketBaseLayers = {};
  const soilLayers = {};
  const elements = {};
  let waterHistoryLayer;

  const t = (key) => translations[language][key] || translations.en[key] || key;
  const escapeHtml = (value) => String(value == null ? "" : value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[character]));

  function setStatus(message, isError) {
    statusRenderer = typeof message === "function" ? message : () => message || "";
    statusIsError = Boolean(isError);
    renderStatus();
  }

  function renderStatus() {
    elements.status.textContent = statusRenderer();
    elements.status.classList.toggle("error", statusIsError);
  }

  function applyTranslations() {
    document.documentElement.lang = language;
    document.title = t("pageTitle");
    document.querySelector('meta[name="description"]').content = t("metaDescription");
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.dataset.i18n;
      if (translations[language][key]) node.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
      node.placeholder = t(node.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
      node.setAttribute("aria-label", t(node.dataset.i18nAria));
    });
    elements.feedback.href = config.feedbackUrl;
    if (villageFeatures.length) {
      document.querySelector(".live-badge").title = `${formatNumber(villageFeatures.length, 0)} ${t("villageCount")}`;
      elements.villageInput.placeholder = `${t("searchPlaceholder")} · ${formatNumber(villageFeatures.length, 0)}`;
    }
    if (selectedArea && selectedArea.village) elements.villageInput.value = villageLabel(selectedArea.village);
    renderVillageOptions();
    if (selectedArea) renderReport();
    renderSources();
    renderStatus();
  }

  function formatNumber(value, digits) {
    if (!Number.isFinite(Number(value))) return "—";
    return new Intl.NumberFormat(language === "hi" ? "hi-IN" : "en", {
      maximumFractionDigits: digits === undefined ? 1 : digits
    }).format(Number(value));
  }

  function initMap() {
    map = L.map("map", { minZoom: config.minZoom, maxZoom: config.maxZoom }).setView(config.center, config.zoom);
    marketBaseLayers.street = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a>"
    });
    marketBaseLayers.satellite = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
      maxZoom: 19, attribution: "Tiles &copy; Esri"
    });
    marketBaseLayers.eox = L.tileLayer(config.services.eoxWmts, {
      minZoom: 6, maxZoom: 18, maxNativeZoom: 14,
      attribution: "<a href=\"https://s2maps.eu/\">Sentinel-2 cloudless by EOX</a> (CC BY-NC-SA 4.0)"
    });
    marketBaseLayers.street.addTo(map);
    waterHistoryLayer = L.tileLayer(config.services.jrcOccurrence, {
      maxZoom: 18, maxNativeZoom: 14, opacity: 0.72,
      attribution: "<a href=\"https://global-surface-water.appspot.com/\">EC JRC / Google Global Surface Water</a> (1984–2024)"
    });
    const soilDefinitions = {
      clay: { map: "/map/clay.map", layer: "clay_0-5cm_mean" },
      sand: { map: "/map/sand.map", layer: "sand_0-5cm_mean" },
      ph: { map: "/map/phh2o.map", layer: "phh2o_0-5cm_mean" }
    };
    Object.keys(soilDefinitions).forEach((key) => {
      const soil = soilDefinitions[key];
      soilLayers[key] = L.tileLayer.wms(config.services.soilWms, {
        map: soil.map, layers: soil.layer, version: "1.1.1", format: "image/png",
        transparent: true, opacity: 0.62, attribution: "<a href=\"https://www.isric.org/explore/soilgrids\">ISRIC SoilGrids</a> (CC BY 4.0)"
      });
    });
    villageLayer = L.layerGroup().addTo(map);
    buyerLayer = L.layerGroup();
    map.on("click", (event) => selectArea(event.latlng.lat, event.latlng.lng, null, true));

    document.querySelectorAll('input[name="basemap"]').forEach((input) => {
      input.addEventListener("change", () => {
        Object.values(marketBaseLayers).forEach((layer) => map.removeLayer(layer));
        marketBaseLayers[input.value].addTo(map);
      });
    });
    document.querySelector("#water-history-toggle").addEventListener("change", (event) => {
      if (event.target.checked) waterHistoryLayer.addTo(map);
      else map.removeLayer(waterHistoryLayer);
    });
    document.querySelectorAll('input[name="soil-layer"]').forEach((input) => {
      input.addEventListener("change", () => {
        Object.values(soilLayers).forEach((layer) => map.removeLayer(layer));
        if (input.value !== "none" && input.checked) soilLayers[input.value].addTo(map);
      });
    });
    document.querySelector("#villages-toggle").addEventListener("change", (event) => {
      if (event.target.checked) villageLayer.addTo(map);
      else map.removeLayer(villageLayer);
    });
    document.querySelector("#buyers-toggle").addEventListener("change", (event) => {
      if (event.target.checked) buyerLayer.addTo(map);
      else map.removeLayer(buyerLayer);
    });
  }

  async function fetchJson(url, options) {
    const response = await fetch(url, options);
    if (!response.ok) throw new Error("HTTP " + response.status + " for " + url);
    return response.json();
  }

  function featureLatLng(feature) {
    const coordinates = feature && feature.geometry && feature.geometry.coordinates;
    if (!coordinates || coordinates.length < 2) return null;
    return [Number(coordinates[1]), Number(coordinates[0])];
  }

  function villageLabel(feature) {
    const properties = feature.properties || {};
    if (language === "hi" && properties.village_name_hi) return properties.village_name_hi;
    return properties.village_name_en || properties.village_name || properties.name || "";
  }

  function localVillageCache() {
    try {
      const raw = localStorage.getItem("gumla-villages-cache-v1");
      if (!raw) return null;
      const cache = JSON.parse(raw);
      return cache && Array.isArray(cache.features) ? cache : null;
    } catch (error) {
      return null;
    }
  }

  function cacheIsStale(cache) {
    const retrieved = Date.parse(cache && cache.metadata && cache.metadata.retrieved_at);
    return !Number.isFinite(retrieved) || Date.now() - retrieved > config.cacheMaxAgeDays * 86400000;
  }

  function drawVillages() {
    villageLayer.clearLayers();
    villageFeatures.forEach((feature) => {
      const latlng = featureLatLng(feature);
      if (!latlng) return;
      const marker = L.circleMarker(latlng, {
        radius: 4, color: "#174e38", weight: 1.5, fillColor: "#f7fff7", fillOpacity: 0.95
      }).bindTooltip(escapeHtml(villageLabel(feature)));
      marker.on("click", () => chooseVillage(feature));
      villageLayer.addLayer(marker);
    });
  }

  function renderVillageOptions() {
    if (!elements.options) return;
    const query = elements.villageInput.value.trim().toLocaleLowerCase();
    const filtered = villageFeatures.filter((feature) => {
      const properties = feature.properties || {};
      return [
        properties.village_name, properties.village_name_en, properties.village_name_hi, properties.block
      ].filter(Boolean).some((value) => String(value).toLocaleLowerCase().includes(query));
    });
    const groups = new Map();
    filtered.forEach((feature) => {
      const block = feature.properties.block || t("blockUnknown");
      if (!groups.has(block)) groups.set(block, []);
      groups.get(block).push(feature);
    });
    const html = Array.from(groups.entries()).sort((a, b) => a[0].localeCompare(b[0], language))
      .map(([block, features]) =>
        `<div class="village-group-heading">${escapeHtml(block)}</div>` +
        features.map((feature) => `<button class="village-option" type="button" role="option" data-osm-id="${escapeHtml(feature.properties.osm_id)}">` +
          `<span>${escapeHtml(villageLabel(feature))}</span><small>${escapeHtml(feature.properties.place || "")}</small></button>`).join("")
      ).join("");
    elements.options.innerHTML = html || `<p class="village-no-results">${escapeHtml(query ? t("noSearchResults") : t("noVillages"))}</p>`;
    elements.options.querySelectorAll("[data-osm-id]").forEach((button) => {
      button.addEventListener("click", () => {
        const feature = villageFeatures.find((candidate) => candidate.properties.osm_id === button.dataset.osmId);
        if (feature) chooseVillage(feature);
      });
    });
  }

  function openVillageOptions() {
    elements.options.hidden = false;
    elements.villageInput.setAttribute("aria-expanded", "true");
    elements.villageToggle.setAttribute("aria-expanded", "true");
    renderVillageOptions();
  }

  function closeVillageOptions() {
    elements.options.hidden = true;
    elements.villageInput.setAttribute("aria-expanded", "false");
    elements.villageToggle.setAttribute("aria-expanded", "false");
  }

  function buildOverpassQuery() {
    return '[out:json][timeout:25];relation(1972015);map_to_area->.gumla;' +
      '(node(area.gumla)["place"~"^(village|hamlet|town)$"];' +
      'way(area.gumla)["place"~"^(village|hamlet|town)$"];' +
      'relation(area.gumla)["place"~"^(village|hamlet|town)$"];);out center tags;';
  }

  function featuresFromOverpass(elementsList) {
    const features = [];
    const seen = new Set();
    elementsList.forEach((element) => {
      const tags = element.tags || {};
      if (!["village", "hamlet", "town"].includes(tags.place)) return;
      const name = tags.name || tags["name:en"];
      if (!name) return;
      const lat = element.lat !== undefined ? element.lat : element.center && element.center.lat;
      const lon = element.lon !== undefined ? element.lon : element.center && element.center.lon;
      if (!Number.isFinite(Number(lat)) || !Number.isFinite(Number(lon))) return;
      const id = `${element.type}${element.id}`;
      if (seen.has(id)) return;
      seen.add(id);
      features.push({
        type: "Feature",
        geometry: { type: "Point", coordinates: [Number(lon), Number(lat)] },
        properties: {
          osm_id: id, village_name: name, village_name_en: tags["name:en"] || name,
          village_name_hi: tags["name:hi"] || null, place: tags.place,
          block: tags.block || tags["addr:block"] || tags["addr:subdistrict"] || null
        }
      });
    });
    return features;
  }

  async function refreshVillageCacheIfNeeded(cache) {
    if (!cacheIsStale(cache)) return cache;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 25000);
    try {
      const response = await fetch(config.services.overpass, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8" },
        body: "data=" + encodeURIComponent(buildOverpassQuery()),
        signal: controller.signal
      });
      if (!response.ok) throw new Error("Overpass HTTP " + response.status);
      const payload = await response.json();
      const features = featuresFromOverpass(payload.elements || []);
      if (!features.length) throw new Error("Overpass returned no named places");
      const refreshed = {
        type: "FeatureCollection",
        metadata: {
          district: "Gumla", state: "Jharkhand", source: "OpenStreetMap Overpass API",
          attribution: "© OpenStreetMap contributors, ODbL", boundary_relation: 1972015,
          retrieved_at: new Date().toISOString(), feature_count: features.length,
          block_field: "OSM tags only; blank where no block tag is mapped"
        },
        features
      };
      localStorage.setItem("gumla-villages-cache-v1", JSON.stringify(refreshed));
      villageRefreshFailed = false;
      villageRefreshSucceeded = true;
      return refreshed;
    } catch (error) {
      villageRefreshFailed = true;
      villageRefreshSucceeded = false;
      return cache;
    } finally {
      clearTimeout(timeout);
    }
  }

  async function loadVillages() {
    const path = `${config.dataPath}/${config.files.villages}`;
    let cache = localVillageCache();
    if (!cache) cache = await fetchJson(path);
    cache = await refreshVillageCacheIfNeeded(cache);
    villageMetadata = cache.metadata || null;
    villageFeatures = (cache.features || []).filter((feature) => featureLatLng(feature) && feature.properties);
    if (!villageFeatures.length) throw new Error("Village cache contains no usable locations");
    drawVillages();
    renderVillageOptions();
    const count = Number(cache.metadata && cache.metadata.feature_count) || villageFeatures.length;
    document.querySelector(".live-badge").setAttribute("title", `${count} ${t("villageCount")}`);
    elements.villageInput.placeholder = `${t("searchPlaceholder")} · ${formatNumber(count, 0)}`;
    renderSources(cache);
  }

  function chooseVillage(feature) {
    const latlng = featureLatLng(feature);
    if (!latlng) return;
    elements.villageInput.value = villageLabel(feature);
    closeVillageOptions();
    map.setView(latlng, Math.max(map.getZoom(), 13));
    selectArea(latlng[0], latlng[1], feature, false);
  }

  function selectArea(lat, lon, village, wasMapTap) {
    selectedArea = {
      lat: Number(lat), lon: Number(lon), village: village || null,
      radiusKm: Number(elements.radius.value) || config.locationRadiusKm,
      selectedAt: new Date().toISOString()
    };
    if (!selectedArea.village) elements.villageInput.value = "";
    elements.reportEmpty.hidden = true;
    const requestId = ++selectionGeneration;
    buyerGeneration += 1;
    weatherData = null;
    soilData = null;
    buyerData = [];
    buyerSource = "";
    weatherError = false;
    soilError = false;
    buyerError = false;
    buyerLoaded = false;
    buyerLiveFailed = false;
    if (areaCircle) map.removeLayer(areaCircle);
    areaCircle = L.circle([selectedArea.lat, selectedArea.lon], {
      radius: selectedArea.radiusKm * 1000, color: "#276749", weight: 2,
      fillColor: "#74b889", fillOpacity: 0.12
    }).addTo(map);
    if (wasMapTap && map.getZoom() < 12) map.setView([selectedArea.lat, selectedArea.lon], 12);
    activeTab = "overview";
    setStatus(() => wasMapTap ? t("locationSet") : "");
    renderReport();
    loadWeather().then((data) => {
      if (requestId === selectionGeneration) weatherData = data;
    }).catch(() => {
      if (requestId === selectionGeneration) weatherError = true;
    }).then(() => { if (requestId === selectionGeneration) renderReport(); });
    loadSoil().then((data) => {
      if (requestId === selectionGeneration) soilData = data;
    }).catch(() => {
      if (requestId === selectionGeneration) soilError = true;
    }).then(() => { if (requestId === selectionGeneration) renderReport(); });
    const currentBuyerGeneration = buyerGeneration;
    loadBuyers(currentBuyerGeneration).catch(() => {
      if (requestId === selectionGeneration && currentBuyerGeneration === buyerGeneration) buyerError = true;
    }).then(() => {
      if (requestId === selectionGeneration && currentBuyerGeneration === buyerGeneration) renderReport();
    });
  }

  function setLocation(position) {
    selectArea(position.coords.latitude, position.coords.longitude, null, false);
    map.setView([position.coords.latitude, position.coords.longitude], 12);
  }

  function requestLocation() {
    if (!navigator.geolocation) {
      setStatus(() => t("geolocationDenied"), true);
      return;
    }
    setStatus(() => t("loading"));
    navigator.geolocation.getCurrentPosition(setLocation, () => {
      setStatus(() => t("geolocationDenied"), true);
    }, { enableHighAccuracy: false, timeout: 12000, maximumAge: 300000 });
  }

  function weatherRequestUrl() {
    const url = new URL(config.services.openMeteo);
    url.searchParams.set("latitude", selectedArea.lat);
    url.searchParams.set("longitude", selectedArea.lon);
    url.searchParams.set("daily", "precipitation_sum,temperature_2m_max,temperature_2m_min,et0_fao_evapotranspiration");
    url.searchParams.set("hourly", "soil_moisture_0_to_7cm,soil_moisture_7_to_28cm");
    url.searchParams.set("forecast_days", "7");
    url.searchParams.set("timezone", "Asia/Kolkata");
    return url.toString();
  }

  async function loadWeather() {
    const response = await fetchJson(weatherRequestUrl());
    if (!response.daily || !response.daily.time) throw new Error("Open-Meteo response has no daily forecast");
    return response;
  }

  function extractSoilRest(payload) {
    const layers = payload && payload.properties && payload.properties.layers;
    if (!Array.isArray(layers)) return null;
    const values = {};
    layers.forEach((layer) => {
      const depth = (layer.depths || []).find((item) => item.label === "0-5cm" || item.label === "0-5 cm") || (layer.depths || [])[0];
      const mean = depth && depth.values && depth.values.mean;
      if (mean !== null && mean !== undefined && Number.isFinite(Number(mean))) values[layer.name] = Number(mean);
    });
    if (!Object.keys(values).length) return null;
    return {
      clay: values.clay === undefined ? null : values.clay / 10,
      sand: values.sand === undefined ? null : values.sand / 10,
      ph: values.phh2o === undefined ? null : values.phh2o / 10,
      source: t("soilSourceRest")
    };
  }

  async function getWmsSoilValue(property) {
    const request = new URL(config.services.soilWms);
    const mapNames = { clay: "/map/clay.map", sand: "/map/sand.map", phh2o: "/map/phh2o.map" };
    const layerNames = { clay: "clay_0-5cm_mean", sand: "sand_0-5cm_mean", phh2o: "phh2o_0-5cm_mean" };
    const delta = 0.012;
    const params = {
      map: mapNames[property], service: "WMS", version: "1.1.1", request: "GetFeatureInfo",
      layers: layerNames[property], query_layers: layerNames[property], styles: "",
      srs: "EPSG:4326",
      bbox: `${selectedArea.lon - delta},${selectedArea.lat - delta},${selectedArea.lon + delta},${selectedArea.lat + delta}`,
      width: 256, height: 256, x: 128, y: 128, info_format: "application/geo+json"
    };
    Object.entries(params).forEach(([key, value]) => request.searchParams.set(key, value));
    const payload = await fetchJson(request.toString());
    const feature = payload.features && payload.features[0];
    const props = feature && feature.properties || payload.properties || {};
    const raw = props.pixel_value !== undefined ? props.pixel_value :
      props[layerNames[property]] !== undefined ? props[layerNames[property]] : null;
    if (raw === null || raw === undefined) return null;
    const value = Number(raw);
    return Number.isFinite(value) ? value : null;
  }

  async function querySoilAtPoint() {
    const url = new URL(config.services.soilRest);
    url.searchParams.set("lon", selectedArea.lon);
    url.searchParams.set("lat", selectedArea.lat);
    ["clay", "sand", "phh2o"].forEach((property) => url.searchParams.append("property", property));
    url.searchParams.set("depth", "0-5cm");
    url.searchParams.set("value", "mean");
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 7000);
    try {
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) throw new Error("SoilGrids REST HTTP " + response.status);
      const values = extractSoilRest(await response.json());
      if (!values) throw new Error("SoilGrids REST returned no values");
      return values;
    } catch (error) {
      const [clay, sand, ph] = await Promise.all([
        getWmsSoilValue("clay"), getWmsSoilValue("sand"), getWmsSoilValue("phh2o")
      ]);
      if (clay === null && sand === null && ph === null) throw error;
      return {
        clay: clay === null ? null : clay / 10,
        sand: sand === null ? null : sand / 10,
        ph: ph === null ? null : ph / 10,
        source: t("soilSourceWms")
      };
    } finally {
      clearTimeout(timeout);
    }
  }

  function estimateTexture(clay, sand) {
    if (!Number.isFinite(clay) || !Number.isFinite(sand)) return null;
    if (clay >= 40) return language === "hi" ? "चिकनी" : "clayey";
    if (sand >= 70) return language === "hi" ? "रेतीली" : "sandy";
    if (sand >= 43 && clay < 20) return language === "hi" ? "बलुई दोमट" : "sandy loam";
    if (clay >= 27) return language === "hi" ? "चिकनी दोमट" : "clay loam";
    return language === "hi" ? "दोमट के आसपास" : "loam-like";
  }

  async function loadSoil() {
    const values = await querySoilAtPoint();
    values.texture = estimateTexture(values.clay, values.sand);
    return values;
  }

  function featureFromOverpass(element) {
    const tags = element.tags || {};
    const location = element.lat !== undefined ? [element.lon, element.lat] :
      element.center ? [element.center.lon, element.center.lat] : null;
    if (!location || !location.every((value) => Number.isFinite(Number(value)))) return null;
    return {
      type: "Feature",
      geometry: { type: "Point", coordinates: [Number(location[0]), Number(location[1])] },
      properties: {
        osm_id: `${element.type}${element.id}`, name: tags.name || tags["name:en"] || "",
        name_hi: tags["name:hi"] || "", category: classifyBuyer(tags),
        tags
      }
    };
  }

  function classifyBuyer(tags) {
    if (tags.amenity === "marketplace") return "marketplace";
    if (tags.shop === "wholesale" || tags.shop === "greengrocer" || tags.shop === "farm") return "produce_buyer";
    if (tags.industrial === "mill" || tags.man_made === "works" || tags.craft === "mill") return "mill";
    if (tags.refrigeration === "yes" || tags.industrial === "cold_storage") return "cold_storage";
    if (tags.amenity === "warehouse" || tags.building === "warehouse" || tags.man_made === "storage") return "warehouse";
    if (tags.office === "ngo" || tags.office === "association" || tags.office === "agricultural") return "office";
    if (tags.office === "company" && /fpo|farmer producer/i.test(`${tags.name || ""} ${tags.operator || ""}`)) return "fpo";
    return "other";
  }

  function buyerOverpassQuery() {
    const radius = Math.round(selectedArea.radiusKm * 1000);
    const lat = selectedArea.lat;
    const lon = selectedArea.lon;
    return `[out:json][timeout:18];(` +
      `nwr(around:${radius},${lat},${lon})["amenity"="marketplace"];` +
      `nwr(around:${radius},${lat},${lon})["shop"~"^(wholesale|greengrocer|farm)$"];` +
      `nwr(around:${radius},${lat},${lon})["industrial"~"^(mill|cold_storage)$"];` +
      `nwr(around:${radius},${lat},${lon})["building"="warehouse"];` +
      `nwr(around:${radius},${lat},${lon})["amenity"="warehouse"];` +
      `nwr(around:${radius},${lat},${lon})["refrigeration"="yes"];` +
      `nwr(around:${radius},${lat},${lon})["craft"="mill"];` +
      `nwr(around:${radius},${lat},${lon})["office"~"^(ngo|association|agricultural|company)$"];` +
      `nwr(around:${radius},${lat},${lon})["man_made"~"^(storage|works)$"];);out center tags;`;
  }

  function distanceKm(feature) {
    if (!feature.geometry || feature.geometry.type !== "Point") return Infinity;
    if (window.turf) {
      return turf.distance(turf.point([selectedArea.lon, selectedArea.lat]), feature, { units: "kilometers" });
    }
    const coordinates = feature.geometry.coordinates;
    const toRadians = (degrees) => degrees * Math.PI / 180;
    const deltaLat = toRadians(coordinates[1] - selectedArea.lat);
    const deltaLon = toRadians(coordinates[0] - selectedArea.lon);
    const haversine = Math.sin(deltaLat / 2) ** 2 +
      Math.cos(toRadians(selectedArea.lat)) * Math.cos(toRadians(coordinates[1])) *
      Math.sin(deltaLon / 2) ** 2;
    return 6371 * 2 * Math.atan2(Math.sqrt(haversine), Math.sqrt(1 - haversine));
  }

  function withinRadius(features) {
    return (features || []).filter((feature) => {
      try { return distanceKm(feature) <= selectedArea.radiusKm; } catch (error) { return false; }
    }).map((feature) => ({ feature, distance: distanceKm(feature) }))
      .sort((a, b) => a.distance - b.distance);
  }

  async function loadSnapshotAndManualBuyers() {
    const [snapshotResult, manualResult] = await Promise.allSettled([
      fetchJson(`${config.dataPath}/${config.files.buyersSnapshot}`),
      fetch(`${config.dataPath}/${config.files.manualBuyers}`).then((response) => {
        if (!response.ok) throw new Error("Manual buyers CSV HTTP " + response.status);
        return response.text();
      })
    ]);
    let features = [];
    if (snapshotResult.status === "fulfilled") {
      features = (snapshotResult.value.features || []).filter((feature) => {
        const properties = feature.properties || {};
        return properties.buyer_candidate === true &&
          ["marketplace", "produce_buyer", "warehouse", "mill", "cold_storage", "fpo"].includes(properties.category);
      });
      buyerSnapshotRetrievedAt = snapshotResult.value.metadata && snapshotResult.value.metadata.retrieved_at || "";
      buyerSource = "buyersSnapshot";
    } else {
      buyerSource = "buyersUnavailable";
    }
    if (manualResult.status === "fulfilled") {
      features = features.concat(parseManualCsv(manualResult.value));
    }
    return features;
  }

  function parseCsvLine(line) {
    const fields = [];
    let value = "";
    let quoted = false;
    for (let index = 0; index < line.length; index += 1) {
      const character = line[index];
      if (character === '"' && quoted && line[index + 1] === '"') {
        value += '"';
        index += 1;
      } else if (character === '"') {
        quoted = !quoted;
      } else if (character === "," && !quoted) {
        fields.push(value);
        value = "";
      } else {
        value += character;
      }
    }
    fields.push(value);
    return fields;
  }

  function parseManualCsv(csv) {
    const lines = csv.split(/\r?\n/).filter((line) => line.trim());
    if (lines.length < 2) return [];
    const headers = parseCsvLine(lines[0]).map((header) => header.trim().toLowerCase());
    return lines.slice(1).map((line, index) => {
      const values = parseCsvLine(line);
      const row = {};
      headers.forEach((header, column) => { row[header] = values[column] || ""; });
      const lat = Number(row.latitude);
      const lon = Number(row.longitude);
      if (!row.name || !Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
      return {
        type: "Feature",
        geometry: { type: "Point", coordinates: [lon, lat] },
        properties: {
          osm_id: `manual-${index}`, name: row.name, name_hi: row.name_hi,
          category: row.category || "other", contact: row.contact, notes: row.notes, manual: true
        }
      };
    }).filter(Boolean);
  }

  async function loadBuyers(requestId) {
    if (buyerController) buyerController.abort();
    const controller = new AbortController();
    buyerController = controller;
    const timeout = setTimeout(() => controller.abort(), 20000);
    let features = [];
    try {
      const response = await fetch(config.services.overpass, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8" },
        body: "data=" + encodeURIComponent(buyerOverpassQuery()),
        signal: controller.signal
      });
      if (!response.ok) throw new Error("Overpass HTTP " + response.status);
      const data = await response.json();
      features = (data.elements || []).map(featureFromOverpass).filter(Boolean);
      buyerSource = "buyersLive";
      buyerLiveFailed = false;
    } catch (error) {
      if (requestId !== buyerGeneration) return [];
      buyerLiveFailed = true;
      features = await loadSnapshotAndManualBuyers();
    } finally {
      clearTimeout(timeout);
      if (buyerController === controller) buyerController = null;
    }
    if (requestId !== buyerGeneration) return [];
    const manualFeatures = buyerLiveFailed ? [] : await fetch(`${config.dataPath}/${config.files.manualBuyers}`)
      .then((response) => response.ok ? response.text() : "")
      .then(parseManualCsv).catch(() => []);
    const combined = features.concat(manualFeatures);
    const unique = new Map();
    combined.forEach((feature, index) => {
      const id = feature.properties && feature.properties.osm_id || `buyer-${index}`;
      if (!unique.has(id)) unique.set(id, feature);
    });
    buyerData = withinRadius(Array.from(unique.values()));
    buyerLoaded = true;
    drawBuyers();
    renderSources();
    return buyerData;
  }

  function buyerLabel(properties) {
    if (language === "hi" && properties.name_hi) return properties.name_hi;
    return properties.name || t(`buyerCategory_${properties.category}`) || t("buyerCategory_other");
  }

  function directionsUrl(feature) {
    const coordinates = feature.geometry.coordinates;
    return `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(coordinates[1] + "," + coordinates[0])}`;
  }

  function drawBuyers() {
    buyerLayer.clearLayers();
    buyerData.forEach(({ feature, distance }) => {
      const coordinates = feature.geometry.coordinates;
      const properties = feature.properties || {};
      const marker = L.circleMarker([coordinates[1], coordinates[0]], {
        radius: 7, color: "#7b2cbf", fillColor: "#b28ad2", fillOpacity: 0.9, weight: 2
      });
      const name = buyerLabel(properties);
      marker.bindPopup(`<strong>${escapeHtml(name)}</strong><br>${escapeHtml(t(`buyerCategory_${properties.category}`) || t("buyerCategory_other"))}<br>${formatNumber(distance, 1)} km<br><a href="${directionsUrl(feature)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("buyerDirections"))}</a>`);
      buyerLayer.addLayer(marker);
    });
  }

  function withinRadiusVillages() {
    return withinRadius(villageFeatures.map((feature) => ({
      type: "Feature", geometry: feature.geometry, properties: feature.properties
    })));
  }

  function renderTabs() {
    const tabs = [
      ["overview", "reportTabOverview"], ["weather", "reportTabWeather"], ["soil", "reportTabSoil"],
      ["water", "reportTabWater"], ["buyers", "reportTabBuyers"], ["models", "reportTabModels"]
    ];
    return `<div class="report-tabs" role="tablist">${tabs.map(([id, key]) =>
      `<button class="report-tab" id="tab-${id}" role="tab" aria-controls="panel-${id}" aria-selected="${activeTab === id}" data-tab="${id}">${escapeHtml(t(key))}</button>`
    ).join("")}</div>`;
  }

  function renderOverview() {
    const localVillages = withinRadiusVillages();
    const title = selectedArea.village ? villageLabel(selectedArea.village) : t("locationSet");
    const date = weatherData && weatherData.daily && weatherData.daily.time && weatherData.daily.time[0] || "";
    return `<section class="report-panel" id="panel-overview" role="tabpanel" aria-labelledby="tab-overview">
      <h3>${escapeHtml(t("areaTitle"))}: ${escapeHtml(title)}</h3>
      <p>${escapeHtml(t("areaRadius"))}: ${formatNumber(selectedArea.radiusKm, 0)} km</p>
      <p>${escapeHtml(t("areaCenter"))}: ${formatNumber(selectedArea.lat, 4)}, ${formatNumber(selectedArea.lon, 4)}</p>
      ${selectedArea.village ? `<p>${escapeHtml(t("fromVillage"))}: ${escapeHtml(selectedArea.village.properties.block || t("blockUnknown"))}</p>` : ""}
      <p class="muted">${escapeHtml(t("radiusPointNote"))}</p>
      <div class="stat-card"><strong>${formatNumber(localVillages.length, 0)}</strong><span>${escapeHtml(t("villages"))}</span></div>
      ${weatherData ? renderWeatherSummary(weatherData, date) : `<p class="muted">${escapeHtml(t("loading"))}</p>`}
      <p class="model-note">${escapeHtml(t("sampleNotUsed"))}</p>
    </section>`;
  }

  function renderWeatherSummary(data, date) {
    const rain = sum(data.daily.precipitation_sum);
    const et = sum(data.daily.et0_fao_evapotranspiration);
    const delta = rain - et;
    const message = delta < -5
      ? (language === "hi" ? "पूर्वानुमान अवधि में संभावित वाष्पोत्सर्जन बारिश से अधिक है। खेत की नमी और फसल देखकर सिंचाई तय करें।" : "Potential evapotranspiration exceeds forecast rain over this period. Check field moisture and crop stage before irrigating.")
      : (language === "hi" ? "पूर्वानुमान बारिश संभावित वाष्पोत्सर्जन के करीब या अधिक है। खेत की स्थिति देखकर निर्णय लें।" : "Forecast rain is near or above potential evapotranspiration. Decide based on field conditions.");
    return `<div class="weather-summary"><h4>${escapeHtml(t("weatherTitle"))}</h4>
      <p>${escapeHtml(t("rainVsEt"))} (${escapeHtml(date)}): <strong>${formatNumber(rain, 1)} ${escapeHtml(t("unitMm"))}</strong> / <strong>${formatNumber(et, 1)} ${escapeHtml(t("unitMm"))}</strong></p>
      <p><strong>${escapeHtml(t("irrigationHint"))}:</strong> ${escapeHtml(message)}</p></div>`;
  }

  function sum(values) {
    return Array.isArray(values) ? values.reduce((total, value) => total + (Number(value) || 0), 0) : 0;
  }

  function renderWeather() {
    if (weatherError) return `<section class="report-panel" id="panel-weather" role="tabpanel" aria-labelledby="tab-weather"><p class="error">${escapeHtml(t("weatherFailed"))}</p></section>`;
    if (!weatherData) return `<section class="report-panel" id="panel-weather" role="tabpanel" aria-labelledby="tab-weather"><p>${escapeHtml(t("loading"))}</p></section>`;
    const daily = weatherData.daily;
    const hourly = weatherData.hourly || {};
    const moistureByDate = new Map();
    (hourly.time || []).forEach((time, index) => {
      const date = String(time).slice(0, 10);
      const existing = moistureByDate.get(date) || { shallow: [], deep: [] };
      const shallow = hourly.soil_moisture_0_to_7cm && Number(hourly.soil_moisture_0_to_7cm[index]);
      const deep = hourly.soil_moisture_7_to_28cm && Number(hourly.soil_moisture_7_to_28cm[index]);
      if (Number.isFinite(shallow)) existing.shallow.push(shallow);
      if (Number.isFinite(deep)) existing.deep.push(deep);
      moistureByDate.set(date, existing);
    });
    const rows = daily.time.map((day, index) => `<tr><th>${escapeHtml(day)}</th>
      <td>${formatNumber(daily.precipitation_sum[index], 1)} ${escapeHtml(t("unitMm"))}</td>
      <td>${formatNumber(daily.temperature_2m_min[index], 0)}–${formatNumber(daily.temperature_2m_max[index], 0)} ${escapeHtml(t("unitC"))}</td>
      <td>${formatNumber(daily.et0_fao_evapotranspiration[index], 1)} ${escapeHtml(t("unitMm"))}</td>
      <td>${formatDailyMoisture(moistureByDate.get(day), "shallow")} / ${formatDailyMoisture(moistureByDate.get(day), "deep")}</td></tr>`).join("");
    return `<section class="report-panel" id="panel-weather" role="tabpanel" aria-labelledby="tab-weather">
      <h3>${escapeHtml(t("weatherTitle"))} · Open-Meteo</h3>
      <div class="table-wrap"><table class="weather-table"><thead><tr><th>${escapeHtml(t("day"))}</th><th>${escapeHtml(t("rain"))}</th><th>${escapeHtml(t("tempMin"))} / ${escapeHtml(t("tempMax"))}</th><th>${escapeHtml(t("evap"))}</th><th>${escapeHtml(t("soilMoisture"))}<br>0–7 / 7–28 cm</th></tr></thead><tbody>${rows}</tbody></table></div>
      ${renderWeatherSummary(weatherData, daily.time[0])}
      <small>${escapeHtml(t("openMeteoAttribution"))}</small></section>`;
  }

  function formatDailyMoisture(day, layer) {
    if (!day || !day[layer] || !day[layer].length) return "—";
    const average = day[layer].reduce((total, value) => total + value, 0) / day[layer].length;
    return `${formatNumber(average, 3)} m³/m³`;
  }

  function renderSoil() {
    if (soilError) return `<section class="report-panel" id="panel-soil" role="tabpanel" aria-labelledby="tab-soil"><p class="error">${escapeHtml(t("soilFailed"))}</p></section>`;
    if (!soilData) return `<section class="report-panel" id="panel-soil" role="tabpanel" aria-labelledby="tab-soil"><p>${escapeHtml(t("loading"))}</p></section>`;
    if (soilData.clay === null && soilData.sand === null && soilData.ph === null) {
      return `<section class="report-panel" id="panel-soil" role="tabpanel" aria-labelledby="tab-soil"><p>${escapeHtml(t("soilUnavailable"))}</p></section>`;
    }
    const silt = soilData.clay === null || soilData.sand === null ? null : Math.max(0, 100 - soilData.clay - soilData.sand);
    const bars = [
      [t("soilChartClay"), soilData.clay], [t("soilChartSand"), soilData.sand], [t("soilChartSilt"), silt]
    ].filter((item) => Number.isFinite(item[1])).map(([label, value]) =>
      `<div class="bar-row"><span>${escapeHtml(label)}</span><span class="bar-track"><span class="bar-fill soil-fill" style="width:${Math.min(100, Math.max(0, value))}%"></span></span><strong>${formatNumber(value, 1)}%</strong></div>`
    ).join("");
    return `<section class="report-panel" id="panel-soil" role="tabpanel" aria-labelledby="tab-soil">
      <h3>${escapeHtml(t("soilTitle"))}</h3><p>${escapeHtml(t("soilTexture"))}: <strong>${escapeHtml(soilData.texture || "—")}</strong></p>
      <div class="soil-chart">${bars}</div><p>pH: <strong>${soilData.ph === null ? "—" : formatNumber(soilData.ph, 1)}</strong></p>
      <p>${escapeHtml(t("organicUnavailable"))}</p><p class="muted">${escapeHtml(t("soilTextureNote"))}</p>
      <small>${escapeHtml(soilData.source)} · ${escapeHtml(t("soilAttribution"))}</small></section>`;
  }

  function renderWater() {
    return `<section class="report-panel" id="panel-water" role="tabpanel" aria-labelledby="tab-water">
      <h3>${escapeHtml(t("waterTitle"))}</h3><p>${escapeHtml(t("waterPeriod"))}</p>
      <p>${escapeHtml(t("waterSummaryUnavailable"))}</p><p class="muted">${escapeHtml(t("waterNoData"))}</p>
      <small>${escapeHtml(t("jrcAttribution"))}</small></section>`;
  }

  function renderBuyers() {
    if (buyerError) return `<section class="report-panel" id="panel-buyers" role="tabpanel" aria-labelledby="tab-buyers"><p class="error">${escapeHtml(t("buyerFailed"))}</p></section>`;
    if (!buyerLoaded) return `<section class="report-panel" id="panel-buyers" role="tabpanel" aria-labelledby="tab-buyers"><p>${escapeHtml(t("loading"))}</p></section>`;
    const rows = buyerData.slice(0, 10).map(({ feature, distance }) => {
      const properties = feature.properties || {};
      const name = buyerLabel(properties);
      const categoryKey = `buyerCategory_${properties.category}`;
      const contact = properties.contact ? `<p>${escapeHtml(properties.contact)}</p>` : "";
      const note = properties.notes ? `<p>${escapeHtml(properties.notes)}</p>` : "";
      return `<li class="buyer-item"><strong>${escapeHtml(name)}</strong><span class="buyer-distance"> · ${formatNumber(distance, 1)} km</span>
        <p>${escapeHtml(t(categoryKey) || t("buyerCategory_other"))}</p>${contact}${note}
        <a href="${directionsUrl(feature)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("buyerDirections"))}</a></li>`;
    }).join("");
    return `<section class="report-panel" id="panel-buyers" role="tabpanel" aria-labelledby="tab-buyers">
      <h3>${escapeHtml(t("buyersTitle"))}</h3><p class="muted">${escapeHtml(buyerSource ? t(buyerSource) : t("loading"))}</p>
      ${buyerData.length ? `<ol class="buyer-list">${rows}</ol>` : `<p>${escapeHtml(t("noBuyers"))}</p>`}
      ${buyerData.length > 10 ? `<p class="muted">+ ${formatNumber(buyerData.length - 10, 0)} ${escapeHtml(t("moreNearby"))}</p>` : ""}
      ${buyerLiveFailed ? `<p class="model-note">${escapeHtml(t("buyersUnavailable"))} ${escapeHtml(buyerSnapshotRetrievedAt)}</p>` : ""}
      <p class="muted">${escapeHtml(t("buyerNote"))}</p>
      <p><a href="${escapeHtml(config.dataPath)}/${escapeHtml(config.files.manualBuyers)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("manualBuyerCsv"))}</a></p></section>`;
  }

  function renderModels() {
    const models = ["rabi", "ponds", "checkdams", "routes", "crops"];
    return `<section class="report-panel" id="panel-models" role="tabpanel" aria-labelledby="tab-models">
      <h3>${escapeHtml(t("modelsTitle"))}</h3>
      <ul class="model-list">${models.map((model) => `<li><strong>${escapeHtml(t(`model_${model}`))}</strong><span>${escapeHtml(t("modelsComing"))}</span></li>`).join("")}</ul>
    </section>`;
  }

  function renderActivePanel() {
    switch (activeTab) {
      case "weather": return renderWeather();
      case "soil": return renderSoil();
      case "water": return renderWater();
      case "buyers": return renderBuyers();
      case "models": return renderModels();
      default: return renderOverview();
    }
  }

  function renderReport() {
    if (!selectedArea) return;
    elements.report.innerHTML = renderTabs() + renderActivePanel();
    elements.report.querySelectorAll("[data-tab]").forEach((button) => {
      button.addEventListener("click", () => {
        activeTab = button.dataset.tab;
        renderReport();
      });
    });
  }

  function renderSources(cache) {
    const metadata = (cache && cache.metadata) || villageMetadata;
    const sources = [
      `${t("osmAttribution")}${metadata && metadata.retrieved_at ? ` · ${t("cacheFresh")}: ${new Date(metadata.retrieved_at).toLocaleDateString(language)}` : ""}${metadata && metadata.unmatched_place_count ? ` · ${formatNumber(metadata.unmatched_place_count, 0)} ${t("unnamedSkipped")}` : ""}`,
      t("openMeteoAttribution"), t("soilAttribution"),
      `${t("jrcAttribution")} · ${t("waterPeriod")}`, t("eoxAttribution"),
      `${t("osmSnapAttribution")}${buyerSnapshotRetrievedAt ? `: ${new Date(buyerSnapshotRetrievedAt).toLocaleDateString(language)}` : ""} (buyer fallback only; not live)`
    ];
    elements.sources.innerHTML = sources.map((source) => `<li>${escapeHtml(source)}</li>`).join("");
    elements.asOf.textContent = `${t("dataAsOf")}: ${new Date().toLocaleString(language)}. ${t("sampleNotUsed")}`;
  }

  function updateRadius() {
    if (!selectedArea) return;
    selectedArea.radiusKm = Number(elements.radius.value) || config.locationRadiusKm;
    if (areaCircle) map.removeLayer(areaCircle);
    areaCircle = L.circle([selectedArea.lat, selectedArea.lon], {
      radius: selectedArea.radiusKm * 1000, color: "#276749", weight: 2,
      fillColor: "#74b889", fillOpacity: 0.12
    }).addTo(map);
    buyerError = false;
    buyerLoaded = false;
    const requestId = ++buyerGeneration;
    loadBuyers(requestId).catch(() => {
      if (requestId === buyerGeneration) buyerError = true;
    }).then(() => {
      if (requestId === buyerGeneration) renderReport();
    });
    renderReport();
  }

  function bindEvents() {
    elements.villageInput.addEventListener("focus", openVillageOptions);
    elements.villageInput.addEventListener("input", openVillageOptions);
    elements.villageToggle.addEventListener("click", () => {
      if (elements.options.hidden) openVillageOptions();
      else closeVillageOptions();
    });
    elements.villageInput.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeVillageOptions();
      if (event.key === "ArrowDown" && elements.options.hidden) openVillageOptions();
      if (event.key === "Enter" && !elements.options.hidden) {
        const first = elements.options.querySelector("[data-osm-id]");
        if (first) {
          event.preventDefault();
          first.click();
        }
      }
    });
    document.addEventListener("click", (event) => {
      if (!event.target.closest(".village-picker")) closeVillageOptions();
    });
    elements.searchForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const first = elements.options.querySelector("[data-osm-id]");
      if (first) first.click();
      else openVillageOptions();
    });
    elements.locate.addEventListener("click", requestLocation);
    elements.radius.addEventListener("change", updateRadius);
    elements.print.addEventListener("click", () => window.print());
    elements.language.addEventListener("click", () => {
      language = language === "hi" ? "en" : "hi";
      applyTranslations();
    });
  }

  async function initialize() {
    Object.assign(elements, {
      status: document.querySelector("#status-message"),
      villageInput: document.querySelector("#village-input"),
      villageToggle: document.querySelector("#village-toggle"),
      options: document.querySelector("#village-options"),
      reportEmpty: document.querySelector(".card-empty"),
      searchForm: document.querySelector("#village-search"),
      locate: document.querySelector("#locate-button"),
      radius: document.querySelector("#radius-select"),
      print: document.querySelector("#print-button"),
      language: document.querySelector("#language-toggle"),
      report: document.querySelector("#report-content"),
      feedback: document.querySelector("#feedback-link"),
      sources: document.querySelector("#source-list"),
      asOf: document.querySelector("#data-as-of")
    });
    elements.radius.value = String(config.locationRadiusKm);
    applyTranslations();
    initMap();
    bindEvents();
    try {
      await loadVillages();
      const visibleCount = villageFeatures.length;
      setStatus(() => {
        const notice = villageRefreshFailed ? t("villageRefresh") :
          villageRefreshSucceeded ? t("villageRefreshOk") : t("clickMap");
        return `${formatNumber(visibleCount, 0)} ${t("villageCount")}. ${notice}`;
      }, villageRefreshFailed);
    } catch (error) {
      setStatus(() => `${t("noVillages")} ${error.message}`, true);
    }
  }

  document.addEventListener("DOMContentLoaded", initialize);
})();
