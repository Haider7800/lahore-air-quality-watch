import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { parseCsv, readingsFromCsv } from "../api/_lib/latest-pm25.js";

const sample = readFileSync(new URL("./fixtures/airgradient-sample.csv", import.meta.url), "utf8");

test("CSV parser keeps quoted commas and escaped quotes", () => {
  const rows = parseCsv('"a","b,c","d""e"\n1,2,3\n');
  assert.deepEqual(rows[0], ["a", "b,c", 'd"e']);
  assert.deepEqual(rows[1], ["1", "2", "3"]);
});

test("live export keeps measured values and drops invented or unlicensed rows", () => {
  const parsed = readingsFromCsv(`\uFEFF${sample}`);
  assert.equal(parsed.readings.length, 4);
  assert.equal(parsed.skipped_invalid, 2);
  assert.equal(parsed.skipped_unlicensed, 1);
  assert.equal(parsed.generated_at_utc, "2026-12-24T08:59:41.543Z");

  const barki = parsed.readings.find((row) => row.location_id === "7538226");
  assert.equal(barki.location_name, "Barki, Lahore");
  assert.equal(barki.pm25_ug_m3, 257);
  assert.equal(barki.measured_at_utc, "2026-12-24T08:58:33.000Z");
  assert.equal(barki.in_lahore_area, true);
  assert.equal(barki.licenses[0].name, "CC BY-SA 4.0");

  const gulberg = parsed.readings.find((row) => row.location_name === "Gulberg III");
  assert.equal(gulberg.in_lahore_area, true);

  const karachi = parsed.readings.find((row) => row.location_name === "Karachi Harbour");
  assert.equal(karachi.in_lahore_area, false);
  assert.equal(karachi.pm25_ug_m3, 40.5);

  const community = parsed.readings.find((row) => row.data_source === "SensorCommunity");
  assert.equal(community.licenses[0].name, "DbCL v1.0");
  assert.equal(parsed.readings.some((row) => row.location_name === "Unlicensed row"), false);
  assert.equal(parsed.readings.some((row) => row.pm25_ug_m3 < 0), false);
});

test("Lahore-area rows are listed before other Pakistan monitors", () => {
  const parsed = readingsFromCsv(sample);
  const firstNonLahore = parsed.readings.findIndex((row) => !row.in_lahore_area);
  assert.ok(firstNonLahore > 0);
  assert.ok(parsed.readings.slice(0, firstNonLahore).every((row) => row.in_lahore_area));
});
