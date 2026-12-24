import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";

const summary = JSON.parse(readFileSync(new URL("../public/data/summary.json", import.meta.url)));
const charts = JSON.parse(readFileSync(new URL("../public/data/charts.json", import.meta.url)));
const locations = JSON.parse(readFileSync(new URL("../public/data/locations.json", import.meta.url)));
const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");

test("coverage note says unmonitored places are omitted", () => {
  assert.match(summary.coverage.note, /no monitor|without a monitor/i);
  assert.equal(locations.length, summary.coverage.stations_with_pm25);
  assert.ok(locations.length > 3);
});

test("Lahore charts and city comparison are present", () => {
  assert.ok(charts.reference_daily.Lahore.length > 100);
  assert.ok(charts.lahore_hour_profile.length === 24);
  assert.ok(charts.lahore_season_profile.length >= 3);
  assert.ok(charts.reference_monthly.Karachi.length > 0);
  assert.ok(charts.reference_monthly.Islamabad.length > 0);
  assert.ok(charts.forecast_daily_trace.length > 30);
});

test("each listed location has a series file", () => {
  for (const station of locations) {
    const path = new URL(`../public/data/series/${station.location_id}.json`, import.meta.url);
    assert.equal(existsSync(path), true);
    assert.ok(station.pm25.hourly_rows > 0);
  }
});

test("page includes the location browser and labelled charts", () => {
  assert.match(html, /id="place-search"/);
  assert.match(html, /id="station-map"/);
  assert.match(html, /WHO 2021 24-hour guideline/);
  assert.match(html, /no monitor/);
});

test("page includes the latest reported readings panel", () => {
  assert.match(html, /id="latest"/);
  assert.match(html, /id="live-table"/);
  assert.match(html, /latest reported readings, not a continuous second-by-second stream/i);
  assert.match(html, /AirGradient/);
  assert.match(html, /No reading is invented or filled in/);
});
