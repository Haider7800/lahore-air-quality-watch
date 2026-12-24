const REFRESH_MS = 5 * 60 * 1000;

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function fmt(value, digits = 1) {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number(value).toLocaleString("en-US", { maximumFractionDigits: digits, minimumFractionDigits: digits });
}

function formatWhen(iso) {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return escapeHtml(iso);
  const pkt = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Asia/Karachi",
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).format(date);
  return `${pkt} PKT`;
}

function licenseLinks(licenses) {
  return (licenses || []).map((license) => {
    const name = escapeHtml(license.name || "Licence");
    if (license.url) {
      return `<a href="${escapeHtml(license.url)}" rel="noopener noreferrer">${name}</a>`;
    }
    return name;
  }).join(", ") || "Not listed";
}

function uniqueContributors(readings) {
  const seen = new Map();
  for (const row of readings) {
    if (!row.contributor) continue;
    const key = `${row.contributor}|${row.contributor_url || ""}`;
    if (!seen.has(key)) seen.set(key, row);
  }
  return [...seen.values()];
}

function uniqueLicenses(readings) {
  const seen = new Map();
  for (const row of readings) {
    for (const license of row.licenses || []) {
      const key = `${license.name}|${license.url}`;
      if (!seen.has(key)) seen.set(key, license);
    }
  }
  return [...seen.values()];
}

function statCard(label, value, detail) {
  return `<article class="stat"><div class="label">${label}</div><div class="value">${value}</div><div class="detail">${detail}</div></article>`;
}

function renderFailure(message) {
  const status = document.getElementById("live-status");
  status.dataset.state = "error";
  status.textContent = `${message} The historical OpenAQ snapshot below is unchanged. Places without a monitor are still left out.`;
  document.getElementById("live-stats").innerHTML = "";
  document.getElementById("live-table-body").innerHTML = "";
  document.getElementById("live-count").textContent = "";
}

function filteredReadings(payload) {
  const query = document.getElementById("live-search").value.trim().toLowerCase();
  const scope = document.getElementById("live-scope").value;
  return payload.readings.filter((row) => {
    if (scope === "lahore" && !row.in_lahore_area) return false;
    if (!query) return true;
    const hay = `${row.location_name} ${row.contributor || ""} ${row.data_source || ""}`.toLowerCase();
    return hay.includes(query);
  });
}

function renderLive(payload) {
  const newest = payload.readings.reduce((best, row) => (
    !best || row.measured_at_utc > best.measured_at_utc ? row : best
  ), null);
  const lahoreNewest = payload.readings
    .filter((row) => row.in_lahore_area)
    .reduce((best, row) => (!best || row.measured_at_utc > best.measured_at_utc ? row : best), null);

  document.getElementById("live-status").dataset.state = "ok";
  document.getElementById("live-status").textContent =
    `Fetched ${formatWhen(payload.fetched_at_utc)}. Source export generated ${formatWhen(payload.generated_at_utc)}. These are the latest reported readings, not a continuous second-by-second stream.`;

  document.getElementById("live-stats").innerHTML = [
    statCard("Reporting monitors", payload.monitor_count.toLocaleString("en-US"), "Latest validated outdoor PM2.5 in the Pakistan export"),
    statCard("Lahore area", payload.lahore_area_count.toLocaleString("en-US"), "Name contains Lahore, or coordinates fall in the Lahore display box"),
    statCard(
      "Newest reading",
      newest ? `${fmt(newest.pm25_ug_m3)} µg/m³` : "—",
      newest ? `${newest.location_name} · ${formatWhen(newest.measured_at_utc)}` : "No reading",
    ),
    statCard(
      "Newest Lahore-area reading",
      lahoreNewest ? `${fmt(lahoreNewest.pm25_ug_m3)} µg/m³` : "—",
      lahoreNewest ? `${lahoreNewest.location_name} · ${formatWhen(lahoreNewest.measured_at_utc)}` : "No Lahore-area monitor in this export",
    ),
  ].join("");

  const contributors = uniqueContributors(payload.readings);
  const licenses = uniqueLicenses(payload.readings);
  const contributorText = contributors.length
    ? contributors.map((row) => {
      const name = escapeHtml(row.contributor);
      return row.contributor_url
        ? `<a href="${escapeHtml(row.contributor_url)}" rel="noopener noreferrer">${name}</a>`
        : name;
    }).join(", ")
    : "the monitor contributors listed in the table";

  document.getElementById("live-attribution").innerHTML = `
    Data provided by <a href="https://www.airgradient.com" rel="noopener noreferrer">AirGradient</a>
    from the public <a href="https://www.airgradient.com/map/pakistan" rel="noopener noreferrer">Pakistan map export</a>.
    Contributors in this fetch: ${contributorText}.
    Licences: ${licenseLinks(licenses)}.
    ${escapeHtml(payload.measurement_method || "")}.
    SensorCommunity rows, when present, keep their own listed licence.
  `;

  const rows = filteredReadings(payload);
  document.getElementById("live-count").textContent =
    `${rows.length} of ${payload.readings.length} reporting monitors match. A place with no reporting monitor is not given a guessed value.`;
  document.getElementById("live-table-body").innerHTML = rows.map((row) => `
    <tr>
      <td>
        ${row.location_url ? `<a href="${escapeHtml(row.location_url)}" rel="noopener noreferrer">${escapeHtml(row.location_name)}</a>` : escapeHtml(row.location_name)}
        <div class="note">${row.in_lahore_area ? "Lahore area" : "Pakistan"} · ${escapeHtml(row.sensor_type || "Monitor")}</div>
      </td>
      <td>${fmt(row.pm25_ug_m3)} µg/m³</td>
      <td>${formatWhen(row.measured_at_utc)}<div class="note live-utc">${escapeHtml(row.measured_at_utc)}</div></td>
      <td class="live-extra">${escapeHtml(row.data_source || "Not listed")}${row.contributor ? ` · ${escapeHtml(row.contributor)}` : ""}</td>
      <td class="live-extra">${licenseLinks(row.licenses)}</td>
    </tr>
  `).join("");
}

async function fetchLive() {
  const response = await fetch("/api/latest-pm25", { cache: "no-store" });
  const payload = await response.json().catch(() => null);
  if (!response.ok || !payload || payload.ok !== true || !Array.isArray(payload.readings)) {
    const detail = payload && payload.error ? payload.error : `HTTP ${response.status}`;
    throw new Error(detail);
  }
  return payload;
}

export function startLivePanel() {
  let latestPayload = null;
  let timer = null;

  const rerender = () => {
    if (latestPayload) renderLive(latestPayload);
  };

  document.getElementById("live-search").addEventListener("input", rerender);
  document.getElementById("live-scope").addEventListener("change", rerender);

  async function refresh() {
    try {
      latestPayload = await fetchLive();
      renderLive(latestPayload);
    } catch (error) {
      latestPayload = null;
      renderFailure(`The latest readings could not be loaded: ${error.message}.`);
    }
  }

  refresh();
  timer = window.setInterval(refresh, REFRESH_MS);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") refresh();
  });
  return () => window.clearInterval(timer);
}
