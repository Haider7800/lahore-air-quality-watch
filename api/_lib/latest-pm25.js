const SOURCE_URL = "https://www.airgradient.com/api/air-quality/export?path=%2Fmap%2Fpakistan";
const SOURCE_PAGE = "https://www.airgradient.com/map/pakistan";
const FETCH_TIMEOUT_MS = 12000;

// Display filter only. A monitor is marked Lahore area when its name says Lahore
// or its reported coordinates fall in this box. No reading is created for a place.
const LAHORE_BOX = {
  minLat: 31.25,
  maxLat: 31.7,
  minLon: 74.01,
  maxLon: 74.65,
};

export const LIVE_SOURCE = {
  name: "AirGradient",
  export_url: SOURCE_URL,
  page_url: SOURCE_PAGE,
  attribution: "Data provided by AirGradient",
  note: "Latest validated reporting outdoor PM2.5 from monitors that reported within six hours. These are the latest reported readings, not a continuous second-by-second stream.",
};

function stripBom(text) {
  return text.charCodeAt(0) === 0xfeff ? text.slice(1) : text;
}

export function parseCsv(text) {
  const input = stripBom(String(text ?? ""));
  const rows = [];
  let row = [];
  let field = "";
  let inQuotes = false;

  for (let i = 0; i < input.length; i += 1) {
    const char = input[i];
    if (inQuotes) {
      if (char === '"') {
        if (input[i + 1] === '"') {
          field += '"';
          i += 1;
        } else {
          inQuotes = false;
        }
      } else {
        field += char;
      }
      continue;
    }
    if (char === '"') {
      inQuotes = true;
      continue;
    }
    if (char === ",") {
      row.push(field);
      field = "";
      continue;
    }
    if (char === "\n") {
      row.push(field);
      rows.push(row);
      row = [];
      field = "";
      continue;
    }
    if (char === "\r") continue;
    field += char;
  }
  if (field.length || row.length) {
    row.push(field);
    rows.push(row);
  }
  return rows.filter((entry) => entry.some((value) => value !== ""));
}

function parseLicenses(raw) {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((item) => item && (item.name || item.url))
      .map((item) => ({
        name: item.name || "",
        url: item.url || "",
      }));
  } catch {
    return [];
  }
}

function finiteNumber(value) {
  if (value === null || value === undefined || value === "") return null;
  const number = Number(value);
  return Number.isFinite(number) ? number : null;
}

function isLahoreArea(name, latitude, longitude) {
  if (String(name || "").toLowerCase().includes("lahore")) return true;
  if (latitude === null || longitude === null) return false;
  return (
    latitude >= LAHORE_BOX.minLat
    && latitude <= LAHORE_BOX.maxLat
    && longitude >= LAHORE_BOX.minLon
    && longitude <= LAHORE_BOX.maxLon
  );
}

export function readingsFromCsv(text) {
  const rows = parseCsv(text);
  if (!rows.length) {
    throw new Error("The live export was empty");
  }
  const header = rows[0].map((name) => name.trim());
  const index = Object.fromEntries(header.map((name, i) => [name, i]));
  const required = ["location_id", "location_name", "measured_at_utc", "pm25_ug_m3", "licenses_json"];
  for (const column of required) {
    if (!(column in index)) {
      throw new Error(`The live export is missing ${column}`);
    }
  }

  const readings = [];
  let skipped_invalid = 0;
  let skipped_unlicensed = 0;

  for (const row of rows.slice(1)) {
    const value = (column) => (index[column] === undefined ? "" : row[index[column]] ?? "");
    const licenses = parseLicenses(value("licenses_json"));
    if (!licenses.length) {
      skipped_unlicensed += 1;
      continue;
    }
    const pm25 = finiteNumber(value("pm25_ug_m3"));
    const measuredAt = value("measured_at_utc").trim();
    const measuredMs = Date.parse(measuredAt);
    const latitude = finiteNumber(value("latitude"));
    const longitude = finiteNumber(value("longitude"));
    const locationId = value("location_id").trim();
    const locationName = value("location_name").trim();
    if (!locationId || !locationName || pm25 === null || pm25 < 0 || !Number.isFinite(measuredMs)) {
      skipped_invalid += 1;
      continue;
    }
    readings.push({
      location_id: locationId,
      location_name: locationName,
      pm25_ug_m3: pm25,
      measured_at_utc: new Date(measuredMs).toISOString(),
      sensor_type: value("sensor_type").trim() || null,
      latitude,
      longitude,
      data_source: value("data_source").trim() || null,
      data_source_url: value("data_source_url").trim() || null,
      contributor: value("contributor").trim() || null,
      contributor_url: value("contributor_url").trim() || null,
      licenses,
      location_url: value("location_url").trim() || null,
      in_lahore_area: isLahoreArea(locationName, latitude, longitude),
    });
  }

  readings.sort((a, b) => {
    if (a.in_lahore_area !== b.in_lahore_area) return a.in_lahore_area ? -1 : 1;
    return b.measured_at_utc.localeCompare(a.measured_at_utc);
  });

  const generated = rows[1] ? (rows[1][index.generated_at_utc] || "").trim() : "";
  const method = rows[1] ? (rows[1][index.measurement_method] || "").trim() : "";

  return {
    generated_at_utc: generated || null,
    measurement_method: method || LIVE_SOURCE.note,
    skipped_invalid,
    skipped_unlicensed,
    readings,
  };
}

export async function loadLatestPm25(fetchImpl = fetch) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
  let response;
  try {
    response = await fetchImpl(SOURCE_URL, {
      method: "GET",
      headers: {
        Accept: "text/csv",
        "User-Agent": "LahoreAirQualityWatch/1.0 (https://github.com/Haider7800/lahore-air-quality-watch)",
      },
      signal: controller.signal,
    });
  } catch (error) {
    if (error && error.name === "AbortError") {
      throw new Error("The live export timed out");
    }
    throw new Error("The live export could not be reached");
  } finally {
    clearTimeout(timer);
  }

  if (!response.ok) {
    throw new Error(`The live export returned HTTP ${response.status}`);
  }

  const csv = await response.text();
  const parsed = readingsFromCsv(csv);
  if (!parsed.readings.length) {
    throw new Error("The live export had no licensed PM2.5 readings");
  }

  return {
    ok: true,
    fetched_at_utc: new Date().toISOString(),
    source: LIVE_SOURCE,
    generated_at_utc: parsed.generated_at_utc,
    measurement_method: parsed.measurement_method,
    monitor_count: parsed.readings.length,
    lahore_area_count: parsed.readings.filter((row) => row.in_lahore_area).length,
    skipped_invalid: parsed.skipped_invalid,
    skipped_unlicensed: parsed.skipped_unlicensed,
    readings: parsed.readings,
  };
}
