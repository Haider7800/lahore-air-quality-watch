import Chart from "chart.js/auto";
import { startLivePanel } from "./live.js";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const COLORS = {
  Lahore: "#9a3412",
  Karachi: "#0f6e6b",
  Islamabad: "#1e4d8c",
  Peshawar: "#6d28d9",
};
const WHO_NOTE = "WHO 24-hour guideline, 15 µg/m³";

const charts = {};
let locations = [];
let selectedId = 8664;

const chartDefaults = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { labels: { boxWidth: 12, color: "#1d1914" } },
  },
  scales: {
    x: {
      ticks: { color: "#5e564c", maxRotation: 0 },
      grid: { color: "rgba(29,25,20,0.06)" },
      title: { display: true, color: "#5e564c" },
    },
    y: {
      ticks: { color: "#5e564c" },
      grid: { color: "rgba(29,25,20,0.06)" },
      title: { display: true, text: "PM2.5 (µg/m³)", color: "#5e564c" },
    },
  },
};

function fmt(value, digits = 1) {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number(value).toLocaleString("en-US", { maximumFractionDigits: digits, minimumFractionDigits: digits });
}

function hourLabel(hour) {
  return `${String(hour).padStart(2, "0")}:00`;
}

function completeDaily(rows) {
  return rows.filter((row) => row.complete).map((row) => ({ x: row.date, y: row.mean }));
}

function statCard(label, value, detail) {
  return `<article class="stat"><div class="label">${label}</div><div class="value">${value}</div><div class="detail">${detail}</div></article>`;
}

function withAxes(xTitle, extra = {}) {
  return {
    ...chartDefaults,
    ...extra,
    scales: {
      x: { ...chartDefaults.scales.x, title: { display: true, text: xTitle, color: "#5e564c" }, ...(extra.scales?.x || {}) },
      y: { ...chartDefaults.scales.y, ...(extra.scales?.y || {}) },
    },
  };
}

function whoDataset(labels) {
  return {
    label: WHO_NOTE,
    data: labels.map(() => 15),
    borderColor: "#6b7280",
    borderDash: [6, 4],
    pointRadius: 0,
    borderWidth: 1.4,
    fill: false,
  };
}

function makeChart(id, config, height = 380) {
  const canvas = document.getElementById(id);
  canvas.parentElement.style.height = `${height}px`;
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(canvas, config);
  return charts[id];
}

async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${path}`);
  return response.json();
}

function renderHero(summary) {
  const lahore = summary.lahore_reference;
  const coverage = summary.coverage;
  document.getElementById("hero-lede").textContent =
    `${coverage.stations_with_pm25.toLocaleString("en-US")} monitors in ${coverage.places_with_monitors.toLocaleString("en-US")} places have cleaned PM2.5 measurements in this extract. Lahore’s long reference record runs from ${lahore.summary.first_hour_local.slice(0, 10)} to ${lahore.summary.last_hour_local.slice(0, 10)}.`;
  document.getElementById("coverage-note").textContent = coverage.note;
  document.getElementById("hero-stats").innerHTML = [
    statCard("Monitors with PM2.5", coverage.stations_with_pm25.toLocaleString("en-US"), `${coverage.places_with_monitors} places with at least one monitor`),
    statCard("Lahore valid hours", lahore.summary.hourly_rows.toLocaleString("en-US"), `${lahore.audit.raw_rows.toLocaleString("en-US")} raw rows, ${lahore.audit.dropped_negative_or_sentinel.toLocaleString("en-US")} negative or sentinel values removed`),
    statCard("Lahore median hour", `${fmt(lahore.summary.median_hourly_ugm3)} µg/m³`, `Mean ${fmt(lahore.summary.mean_hourly_ugm3)} µg/m³`),
    statCard("Collected", summary.collected_at_utc_date, "OpenAQ public S3 archive"),
  ].join("");
}

function project(lat, lon) {
  const minLon = 60.8;
  const maxLon = 77.9;
  const minLat = 23.5;
  const maxLat = 37.2;
  const x = 30 + ((lon - minLon) / (maxLon - minLon)) * 580;
  const y = 20 + ((maxLat - lat) / (maxLat - minLat)) * 680;
  return [x, y];
}

function renderMap(outline) {
  const svg = document.getElementById("station-map");
  const parts = [];
  if (outline?.rings) {
    for (const ring of outline.rings) {
      const d = ring.map((point, index) => {
        const [x, y] = project(point[1], point[0]);
        return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
      }).join(" ");
      parts.push(`<path d="${d}" fill="#efe6d6" stroke="#b7aa98" stroke-width="1.2"></path>`);
    }
  }
  for (const station of locations) {
    const [x, y] = project(station.latitude, station.longitude);
    parts.push(`<circle class="map-dot" data-id="${station.location_id}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.2"><title>${station.display_name} · ${station.place}</title></circle>`);
  }
  svg.innerHTML = parts.join("");
  svg.querySelectorAll(".map-dot").forEach((dot) => {
    dot.addEventListener("click", () => selectStation(Number(dot.dataset.id)));
  });
}

function filteredLocations() {
  const query = document.getElementById("place-search").value.trim().toLowerCase();
  const place = document.getElementById("place-filter").value;
  return locations.filter((station) => {
    const hay = `${station.place} ${station.display_name} ${station.provider}`.toLowerCase();
    return (!query || hay.includes(query)) && (!place || station.place === place);
  });
}

function renderLocationList() {
  const rows = filteredLocations();
  document.getElementById("browser-count").textContent =
    `${rows.length} of ${locations.length} monitors match. Places without a monitor are not listed.`;
  document.getElementById("location-list").innerHTML = rows.map((station) => `
    <button type="button" class="location-item${station.location_id === selectedId ? " active" : ""}" data-id="${station.location_id}">
      <strong>${station.display_name}</strong>
      <span>${station.place} · ${station.instrument_class} · ${station.pm25.complete_days} complete days · ${station.pm25.first_hour_local.slice(0, 10)} to ${station.pm25.last_hour_local.slice(0, 10)}</span>
    </button>
  `).join("");
  document.querySelectorAll(".location-item").forEach((button) => {
    button.addEventListener("click", () => selectStation(Number(button.dataset.id)));
  });
  document.querySelectorAll(".map-dot").forEach((dot) => {
    dot.classList.toggle("active", Number(dot.dataset.id) === selectedId);
  });
}

async function selectStation(locationId) {
  selectedId = locationId;
  const station = locations.find((row) => row.location_id === locationId);
  if (!station) return;
  renderLocationList();
  let series;
  try {
    series = await loadJson(`/data/series/${locationId}.json`);
  } catch (err) {
    // Deployments that ship the combined bundle instead of one file per monitor.
    if (!window.__seriesBundle) window.__seriesBundle = loadJson("/data/series_bundle.json");
    const bundle = await window.__seriesBundle;
    series = bundle[String(locationId)];
    if (!series) throw err;
  }
  const moved = station.moved
    ? " This location ID changed coordinates by more than 40 km during its record, so the place label uses the latest coordinates."
    : "";
  document.getElementById("selected-title").textContent = `${station.display_name}`;
  document.getElementById("selected-copy").textContent =
    `${station.place}. ${station.instrument_class} from ${station.provider || "an unlisted provider"}. Licence: ${station.license}. Valid hours: ${station.pm25.hourly_rows.toLocaleString("en-US")}, ${station.pm25.first_hour_local.slice(0, 10)} to ${station.pm25.last_hour_local.slice(0, 10)}.${moved}`;

  const latest = station.latest_complete_day;
  document.getElementById("selected-stats").innerHTML = [
    statCard("Median hourly PM2.5", `${fmt(station.pm25.median_hourly_ugm3)} µg/m³`, `Mean ${fmt(station.pm25.mean_hourly_ugm3)} µg/m³`),
    statCard("Complete days", station.pm25.complete_days.toLocaleString("en-US"), `Daily mean needs ${18} valid hours`),
    statCard("Latest complete day", latest ? `${fmt(latest.mean)} µg/m³` : "—", latest ? latest.date : "No day with 18 valid hours"),
    statCard("Peak hour by median", station.peak_hour ? hourLabel(station.peak_hour.hour) : "—", station.peak_hour ? `Median ${fmt(station.peak_hour.median)} µg/m³` : "Not enough hours"),
  ].join("");

  const daily = completeDaily(series.daily);
  const dailyNote = document.getElementById("selected-daily-note");
  if (!daily.length) {
    if (charts["chart-selected-daily"]) {
      charts["chart-selected-daily"].destroy();
      delete charts["chart-selected-daily"];
    }
    dailyNote.textContent = "This monitor has no day with at least 18 valid hours, so no daily mean is plotted. Hourly readings, where present, are still summarised above.";
    document.getElementById("chart-selected-daily").style.display = "none";
    document.getElementById("chart-selected-daily").parentElement.style.height = "auto";
  } else {
    document.getElementById("chart-selected-daily").style.display = "block";
    dailyNote.textContent = "The dashed line is the WHO 2021 24-hour guideline of 15 µg/m³, defined as the 99th percentile. It is not a limit every day must meet.";
    makeChart("chart-selected-daily", {
      type: "line",
      data: {
        datasets: [
          {
            label: `${station.display_name} daily mean PM2.5`,
            data: daily,
            borderColor: "#9a3412",
            pointRadius: 0,
            borderWidth: 1.6,
            tension: 0.15,
          },
          whoDataset(daily.map((row) => row.x)),
        ],
      },
      options: withAxes("Date", {
        plugins: { ...chartDefaults.plugins, title: { display: true, text: "Complete daily means", color: "#1d1914" } },
        scales: { x: { type: "category", ticks: { maxTicksLimit: 8 } } },
      }),
    });
  }

  renderProfileChart("chart-selected-hour", series.hour_profile.length, "No hourly profile is available for this monitor.", () => makeChart("chart-selected-hour", {
    type: "line",
    data: {
      labels: series.hour_profile.map((row) => hourLabel(row.hour)),
      datasets: [{ label: "Median", data: series.hour_profile.map((row) => row.median), borderColor: "#9a3412", tension: 0.25, pointRadius: 2 }],
    },
    options: withAxes("Hour of day (Pakistan time)", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "PM2.5 by hour of day", color: "#1d1914" } },
    }),
  }));

  renderProfileChart("chart-selected-season", series.season_profile.length, "No complete day falls in a season yet, so the season chart is not drawn.", () => makeChart("chart-selected-season", {
    type: "bar",
    data: {
      labels: series.season_profile.map((row) => row.season),
      datasets: [{ label: "Median daily mean", data: series.season_profile.map((row) => row.median), backgroundColor: "#0f6e6b" }],
    },
    options: withAxes("Season", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "PM2.5 by season", color: "#1d1914" } },
    }),
  }));

  renderProfileChart("chart-selected-month", series.month_profile.length, "No complete day is available yet, so the month chart is not drawn.", () => makeChart("chart-selected-month", {
    type: "bar",
    data: {
      labels: series.month_profile.map((row) => MONTHS[row.month - 1]),
      datasets: [{ label: "Median daily mean", data: series.month_profile.map((row) => row.median), backgroundColor: "#1e4d8c" }],
    },
    options: withAxes("Month", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "PM2.5 by calendar month", color: "#1d1914" } },
    }),
  }));

  renderHealth(station);
}

function renderProfileChart(id, count, emptyText, draw) {
  const canvas = document.getElementById(id);
  const card = canvas.parentElement;
  let note = card.querySelector(".chart-note");
  if (!note) {
    note = document.createElement("p");
    note.className = "chart-note";
    card.appendChild(note);
  }
  if (!count) {
    if (charts[id]) {
      charts[id].destroy();
      delete charts[id];
    }
    canvas.style.display = "none";
    card.style.height = "auto";
    note.textContent = emptyText;
    return;
  }
  canvas.style.display = "block";
  note.textContent = "";
  draw();
}

function renderHealth(station) {
  const latest = station.latest_complete_day;
  const band = station.health_band;
  const comparison = station.month_comparison;
  if (!latest || !band) {
    document.getElementById("health-card").innerHTML = `<p>This monitor has no complete daily mean yet, so no 24-hour health category is shown.</p>`;
    return;
  }
  const compareText = comparison
    ? `That day is ${fmt(Math.abs(comparison.latest_minus_month_median))} µg/m³ ${comparison.latest_minus_month_median >= 0 ? "above" : "below"} this monitor’s median for the same calendar month (${fmt(comparison.month_median)} µg/m³ across ${comparison.month_days} complete days).`
    : "There are not yet 8 complete days in this calendar month, so no month comparison is shown.";
  document.getElementById("health-card").innerHTML = `
    <p class="eyebrow">${station.display_name} · ${latest.date}</p>
    <h3>${band.category}</h3>
    <p>The latest complete daily mean is <strong>${fmt(latest.mean)} µg/m³</strong>. On the US EPA 2024 PM2.5 scale for a 24-hour average, that falls in <strong>${band.category}</strong>.</p>
    <p>${band.note}</p>
    <p>${compareText}</p>
    <p class="note">These EPA categories are a communication scale. They are not an official advisory for Pakistan, and they are not applied to hourly readings.</p>
  `;
}

function renderLahore(chartData) {
  const daily = completeDaily(chartData.reference_daily.Lahore);
  makeChart("chart-lahore-daily", {
    type: "line",
    data: {
      datasets: [
        {
          label: "Lahore daily mean PM2.5",
          data: daily,
          borderColor: COLORS.Lahore,
          backgroundColor: "rgba(154, 52, 18, 0.12)",
          pointRadius: 0,
          borderWidth: 1.6,
          tension: 0.15,
          fill: true,
        },
        whoDataset(daily.map((row) => row.x)),
      ],
    },
    options: withAxes("Date", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Complete daily means, US Diplomatic Post: Lahore", color: "#1d1914" } },
      scales: { x: { type: "category", ticks: { maxTicksLimit: 8 } } },
    }),
  });

  makeChart("chart-lahore-monthly", {
    type: "bar",
    data: {
      labels: chartData.reference_monthly.Lahore.map((row) => row.month),
      datasets: [{
        label: "Mean of complete daily means",
        data: chartData.reference_monthly.Lahore.map((row) => row.mean),
        backgroundColor: "rgba(154, 52, 18, 0.78)",
      }],
    },
    options: withAxes("Month", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Lahore monthly PM2.5", color: "#1d1914" } },
      scales: { x: { ticks: { maxTicksLimit: 12 } } },
    }),
  });
}

function renderTiming(summary, chartData) {
  const peakHour = summary.lahore_reference.peak_hour;
  const winter = chartData.lahore_season_profile.find((row) => row.season.startsWith("Winter"));
  const monsoon = chartData.lahore_season_profile.find((row) => row.season.startsWith("Monsoon"));
  document.getElementById("timing-copy").textContent =
    `On this monitor, the highest hourly median is at ${hourLabel(peakHour.hour)} (${fmt(peakHour.median)} µg/m³). Winter complete days have a median daily mean of ${fmt(winter.median)} µg/m³; monsoon days have a median of ${fmt(monsoon.median)} µg/m³.`;

  makeChart("chart-hour", {
    type: "line",
    data: {
      labels: chartData.lahore_hour_profile.map((row) => hourLabel(row.hour)),
      datasets: [
        { label: "Median", data: chartData.lahore_hour_profile.map((row) => row.median), borderColor: COLORS.Lahore, tension: 0.25, pointRadius: 2 },
        { label: "25th percentile", data: chartData.lahore_hour_profile.map((row) => row.p25), borderColor: "#d6b39a", borderDash: [4, 4], pointRadius: 0 },
        { label: "75th percentile", data: chartData.lahore_hour_profile.map((row) => row.p75), borderColor: "#d6b39a", borderDash: [4, 4], pointRadius: 0 },
      ],
    },
    options: withAxes("Hour of day (Pakistan time)", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Lahore PM2.5 by hour of day", color: "#1d1914" } },
    }),
  });

  makeChart("chart-season", {
    type: "bar",
    data: {
      labels: chartData.lahore_season_profile.map((row) => row.season),
      datasets: [{ label: "Median daily mean", data: chartData.lahore_season_profile.map((row) => row.median), backgroundColor: ["#9a3412", "#c2410c", "#0f6e6b", "#b45309"] }],
    },
    options: withAxes("Season", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Lahore PM2.5 by season", color: "#1d1914" } },
    }),
  });

  makeChart("chart-month", {
    type: "bar",
    data: {
      labels: chartData.lahore_month_profile.map((row) => MONTHS[row.month - 1]),
      datasets: [{ label: "Median daily mean", data: chartData.lahore_month_profile.map((row) => row.median), backgroundColor: "rgba(30, 77, 140, 0.78)" }],
    },
    options: withAxes("Month", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Lahore PM2.5 by calendar month", color: "#1d1914" } },
    }),
  });
}

function renderCities(summary, chartData) {
  const overlap = summary.reference_overlap;
  document.getElementById("cities-copy").textContent =
    `On the ${overlap.n_days} complete days shared by the Lahore, Karachi, and Islamabad reference monitors (${overlap.first} to ${overlap.last}), the median of daily means was ${fmt(overlap.cities.Lahore.median_of_daily_means)} µg/m³ in Lahore, ${fmt(overlap.cities.Karachi.median_of_daily_means)} µg/m³ in Karachi, and ${fmt(overlap.cities.Islamabad.median_of_daily_means)} µg/m³ in Islamabad.`;

  document.getElementById("city-stats").innerHTML = ["Lahore", "Karachi", "Islamabad"].map((city) => {
    const station = locations.find((row) => row.display_name.includes(city) && row.instrument_class === "reference" && row.place === city)
      || locations.find((row) => row.location_id === { Lahore: 8664, Karachi: 8156, Islamabad: 8634 }[city]);
    return statCard(
      city,
      `${fmt(overlap.cities[city].median_of_daily_means)} µg/m³`,
      `Shared-day median · ${station ? station.pm25.hourly_rows.toLocaleString("en-US") : "—"} valid hours`,
    );
  }).join("") + statCard("Shared complete days", overlap.n_days.toLocaleString("en-US"), `${overlap.first} to ${overlap.last}`);

  const months = [...new Set(["Lahore", "Karachi", "Islamabad"].flatMap((city) => chartData.reference_monthly[city].map((row) => row.month)))].sort();
  makeChart("chart-city-monthly", {
    type: "line",
    data: {
      labels: months,
      datasets: ["Lahore", "Karachi", "Islamabad"].map((city) => {
        const lookup = Object.fromEntries(chartData.reference_monthly[city].map((row) => [row.month, row.mean]));
        return {
          label: city,
          data: months.map((month) => lookup[month] ?? null),
          borderColor: COLORS[city],
          spanGaps: false,
          pointRadius: 0,
          borderWidth: 2,
          tension: 0.2,
        };
      }),
    },
    options: withAxes("Month", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Monthly mean of complete daily PM2.5", color: "#1d1914" } },
      scales: { x: { ticks: { maxTicksLimit: 10 } } },
    }),
  });

  const seasons = chartData.city_season_profiles.Lahore.map((row) => row.season);
  makeChart("chart-city-season", {
    type: "bar",
    data: {
      labels: seasons,
      datasets: ["Lahore", "Karachi", "Islamabad"].map((city) => ({
        label: city,
        data: seasons.map((season) => chartData.city_season_profiles[city].find((row) => row.season === season)?.median ?? null),
        backgroundColor: COLORS[city],
      })),
    },
    options: withAxes("Season", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Seasonal median daily PM2.5", color: "#1d1914" } },
    }),
  });

  makeChart("chart-city-hour", {
    type: "line",
    data: {
      labels: chartData.city_hour_profiles.Lahore.map((row) => hourLabel(row.hour)),
      datasets: ["Lahore", "Karachi", "Islamabad"].map((city) => ({
        label: city,
        data: chartData.city_hour_profiles[city].map((row) => row.median),
        borderColor: COLORS[city],
        pointRadius: 0,
        tension: 0.25,
      })),
    },
    options: withAxes("Hour of day (Pakistan time)", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Median PM2.5 by hour of day", color: "#1d1914" } },
    }),
  });

  const patternRows = summary.place_patterns.map((place) => {
    const gaps = place.stations.map((station) => station.winter_minus_monsoon).sort((a, b) => a - b);
    const mid = Math.floor(gaps.length / 2);
    const gap = gaps.length % 2 ? gaps[mid] : (gaps[mid - 1] + gaps[mid]) / 2;
    return { label: `${place.place} (${place.stations.length})`, gap };
  }).sort((a, b) => b.gap - a.gap);
  makeChart("chart-season-gap", {
    type: "bar",
    data: {
      labels: patternRows.map((row) => row.label),
      datasets: [{
        label: "Winter median minus monsoon median",
        data: patternRows.map((row) => row.gap),
        backgroundColor: "rgba(154, 52, 18, 0.75)",
      }],
    },
    options: withAxes("Monitor", {
      indexAxis: "y",
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "How much higher winter PM2.5 is than monsoon PM2.5", color: "#1d1914" } },
      scales: {
        x: { title: { display: true, text: "PM2.5 difference (µg/m³)", color: "#5e564c" } },
        y: { ticks: { autoSkip: false, font: { size: 11 } }, title: { display: false } },
      },
    }),
    },
    Math.max(420, patternRows.length * 22 + 90),
  );
}

function renderForecast(summary, chartData) {
  const day = summary.forecast.day_ahead;
  const ridge = day.test_metrics.ridge;
  const persist = day.test_metrics.persistence;
  const spike = day.spike_metrics.ridge_forecast_ge_threshold;
  document.getElementById("forecast-stats").innerHTML = [
    statCard("Held-out hours", ridge.n.toLocaleString("en-US"), `${day.split.test_first.slice(0, 10)} to ${day.split.test_last.slice(0, 10)}`),
    statCard("Day-ahead MAE", `${fmt(ridge.mae, 2)} µg/m³`, `Persistence baseline ${fmt(persist.mae, 2)} µg/m³`),
    statCard("MAE skill vs persistence", `${fmt(day.test_metrics.mae_skill_vs_persistence * 100, 1)}%`, `R² ${fmt(ridge.r2, 3)} · RMSE ${fmt(ridge.rmse, 2)}`),
    statCard("Spike F1 at 150 µg/m³", fmt(spike.f1, 3), `Precision ${fmt(spike.precision, 3)} · recall ${fmt(spike.recall, 3)}`),
  ].join("");

  makeChart("chart-forecast", {
    type: "line",
    data: {
      labels: chartData.forecast_daily_trace.map((row) => row.date),
      datasets: [
        { label: "Observed daily mean", data: chartData.forecast_daily_trace.map((row) => row.observed), borderColor: "#1d1914", pointRadius: 0, borderWidth: 2 },
        { label: "Day-ahead forecast", data: chartData.forecast_daily_trace.map((row) => row.forecast), borderColor: COLORS.Lahore, pointRadius: 0, borderWidth: 2 },
        { label: "Persistence", data: chartData.forecast_daily_trace.map((row) => row.persistence), borderColor: "#1e4d8c", pointRadius: 0, borderWidth: 1.4, borderDash: [5, 4] },
      ],
    },
    options: withAxes("Date", {
      plugins: { ...chartDefaults.plugins, title: { display: true, text: "Held-out day-ahead forecast, daily means of scored hours", color: "#1d1914" } },
      scales: { x: { ticks: { maxTicksLimit: 6, autoSkip: true } } },
    }),
  });

  const next = summary.forecast.next_hour.test_metrics;
  document.getElementById("forecast-explain").innerHTML = `
    <p><strong>What the model does.</strong> For each hour, it uses the current PM2.5, the previous three hours, the value 24 hours earlier, the trailing 24-hour mean, and sine and cosine encodings of the target hour and month, plus weekday. Ridge regression then predicts the reading 24 hours later. The penalty was chosen on 2023 hours only. The model was refit on hours before 2024 and scored on ${ridge.n.toLocaleString("en-US")} later hours.</p>
    <p><strong>What the held-out score says.</strong> Day-ahead MAE is ${fmt(ridge.mae, 2)} µg/m³, against ${fmt(persist.mae, 2)} µg/m³ for persistence. That is an MAE skill of ${fmt(day.test_metrics.mae_skill_vs_persistence * 100, 1)}%. Month-hour climatology, fit on the training period, has MAE ${fmt(day.test_metrics.month_hour_climatology.mae, 2)} µg/m³. On a 24-hour horizon, “same hour yesterday” is the same baseline as persistence, because yesterday’s same hour is the current reading.</p>
    <p><strong>Spike watch.</strong> An hour is treated as a spike when measured PM2.5 is at least 150 µg/m³. Flagging a spike when the day-ahead forecast is at least 150 gives precision ${fmt(spike.precision, 3)}, recall ${fmt(spike.recall, 3)}, and F1 ${fmt(spike.f1, 3)} on the held-out hours (${spike.positives.toLocaleString("en-US")} spike hours). Persistence has F1 ${fmt(day.spike_metrics.persistence_current_hour_ge_threshold.f1, 3)}. This threshold is an operational watch rule for the project, not an official advisory.</p>
    <p><strong>Next-hour check.</strong> The same features one hour ahead reach MAE ${fmt(next.ridge.mae, 2)} µg/m³, only slightly better than persistence at ${fmt(next.persistence.mae, 2)} µg/m³. Next-hour PM2.5 is highly autocorrelated, so the day-ahead score is the more informative test.</p>
  `;
}

function renderCoverage(summary) {
  const places = summary.coverage.places.join(", ");
  document.getElementById("methods-coverage").textContent =
    `Real PM2.5 measurements are shown for ${summary.coverage.stations_with_pm25} monitors in these places: ${places}. A place is listed only because at least one monitor there reported measurements. Cities, towns, and villages with no monitor in this archive are not shown, and no value is estimated for them.`;
  document.querySelector("#coverage-table tbody").innerHTML = locations.map((station) => `
    <tr>
      <td>${station.place}</td>
      <td>${station.display_name}</td>
      <td>${station.provider || "Not listed"} · <a href="${station.explorer_url}">OpenAQ ${station.location_id}</a></td>
      <td>${station.license}</td>
      <td>${station.pm25.hourly_rows.toLocaleString("en-US")}</td>
      <td>${station.pm25.first_hour_local.slice(0, 10)} – ${station.pm25.last_hour_local.slice(0, 10)}</td>
    </tr>
  `).join("");
}

function renderMethods(summary) {
  const lahore = summary.lahore_reference;
  document.getElementById("methods-copy").innerHTML = `
    <p>The OpenAQ v3 API returned HTTP 401 without an API key. Measurements were downloaded from the public OpenAQ S3 archive on ${summary.collected_at_utc_date}. The Lahore reference series is location 8664, ${lahore.source_files.toLocaleString("en-US")} daily files, ${lahore.audit.raw_rows.toLocaleString("en-US")} raw rows.</p>
    <p>Cleaning keeps a row only when the timestamp and value parse, and the value is zero or positive. Negative values, including the −999 missing-data sentinel used by these feeds, are removed. Lahore lost ${lahore.audit.dropped_negative_or_sentinel.toLocaleString("en-US")} such rows. Hourly values are the mean of raw readings inside each Asia/Karachi hour. A daily mean is used only when at least 18 valid hours are present.</p>
    <p>The Lahore, Karachi, and Islamabad comparison uses reference monitors 8664, 8156, and 8634. Shared-day statistics use dates where all three cities have a complete daily mean. Other monitors, including low-cost sensors, stay in the location browser and are labelled by instrument class.</p>
    <p>The forecast never trains on the test hours. Features are built on a continuous hourly clock, so a lag cannot jump across a gap. The trailing 24-hour mean includes the current hour. The historical charts and coverage table are read from the JSON files produced by that pipeline.</p>
    <p>When the page opens, a same-origin request loads AirGradient’s public Pakistan CSV of the latest validated outdoor PM2.5 reading per reporting monitor. The browser does not call AirGradient directly, because that export does not allow cross-origin browser requests. Those live rows are shown as reported. They are not mixed into the historical daily charts, and they are not used to estimate a value for a place with no monitor. If the live request fails, the historical snapshot stays on the page.</p>
    <p>${summary.rules.who_note}</p>
  `;
}

function fillPlaceFilter() {
  const places = [...new Set(locations.map((station) => station.place))].sort();
  document.getElementById("place-filter").innerHTML =
    `<option value="">All monitored places</option>` + places.map((place) => `<option value="${place}">${place}</option>`).join("");
}

function fillHealthTable() {
  const bands = [
    ["Good", "0.0–9.0", "Air quality is satisfactory for most people."],
    ["Moderate", "9.1–35.4", "Acceptable, though some unusually sensitive people may notice effects."],
    ["Unhealthy for sensitive groups", "35.5–55.4", "Children, older adults, and people with heart or lung disease may be affected."],
    ["Unhealthy", "55.5–125.4", "Everyone may begin to feel effects."],
    ["Very unhealthy", "125.5–225.4", "Health alert: more serious effects are possible for everyone."],
    ["Hazardous", "225.5 and above", "Health warning of emergency conditions."],
  ];
  document.getElementById("health-bands").innerHTML = bands.map((row) => `<tr><td>${row[0]}</td><td>${row[1]} µg/m³</td><td>${row[2]}</td></tr>`).join("");
}

async function main() {
  startLivePanel();
  const [summary, chartData, locationRows, outline] = await Promise.all([
    loadJson("/data/summary.json"),
    loadJson("/data/charts.json"),
    loadJson("/data/locations.json"),
    loadJson("/data/pakistan_outline.json"),
  ]);
  locations = locationRows;
  renderHero(summary);
  fillPlaceFilter();
  fillHealthTable();
  renderMap(outline);
  renderLocationList();
  document.getElementById("place-search").addEventListener("input", renderLocationList);
  document.getElementById("place-filter").addEventListener("change", renderLocationList);
  renderLahore(chartData);
  renderTiming(summary, chartData);
  renderCities(summary, chartData);
  renderForecast(summary, chartData);
  renderCoverage(summary);
  renderMethods(summary);
  const start = locations.find((row) => row.location_id === 8664) || locations[0];
  if (start) await selectStation(start.location_id);
}

main().catch((error) => {
  document.getElementById("hero-lede").textContent = `The measured data files could not be loaded: ${error.message}`;
});
