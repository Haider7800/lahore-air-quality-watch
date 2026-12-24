# Lahore Air Quality Watch

This site shows measured PM2.5 for Pakistani places that have monitors. When a person opens the page, it also loads the latest reported outdoor PM2.5 from AirGradient’s public Pakistan export. It includes Lahore charts, city comparisons, and a day-ahead forecast scored on later hours.

Built by Hafiz Haider Ali ([@Haider7800](https://github.com/Haider7800)), BS AI student and AI Engineer.

**Live demo:** [lahore-air-quality-watch.vercel.app](https://lahore-air-quality-watch.vercel.app)

## The problem

Lahore’s fine-particle pollution changes by hour and by season. Many Pakistani towns have no public monitor. This app reads real monitor files and shows only the places those files cover. If a village or town has no monitor, the app leaves it out. It does not invent a reading for that place.

## What the app shows

- The latest reported PM2.5 from each monitor in AirGradient’s public Pakistan export, with the measurement time and the time the page fetched the data. These are the latest reported readings, not a continuous second-by-second stream. The page refreshes that list every five minutes while it stays open.
- A searchable list and map of every monitor in this extract: 507 stations in 77 places.
- Lahore daily PM2.5, monthly means, hour-of-day pattern, and season pattern.
- Lahore, Karachi, and Islamabad reference monitors on the days all three have a complete daily mean.
- A health guide that maps the latest complete daily mean to the US EPA 2024 PM2.5 categories. Those categories are for a 24-hour average. They are a reading aid, not an official Pakistani advisory.
- A day-ahead Lahore forecast and a spike watch, scored only on later hours.

The WHO 2021 24-hour PM2.5 guideline of 15 µg/m³ is drawn only on daily-mean charts. WHO defines that guideline as the 99th percentile, about 3 to 4 exceedance days a year. It is not a limit every day must meet. It is not drawn on hourly, monthly, or seasonal charts.

Screenshots and a short walkthrough are in [docs/](docs/).

## Coverage

Data were collected on 2026-12-23 from the OpenAQ public S3 archive.

- 507 monitors with cleaned PM2.5
- 77 place labels used for browsing
- 2,501,126 valid hourly PM2.5 values
- First valid hour: 2019-05-23 03:00 Asia/Karachi
- Last valid hour: 2026-12-21 00:00 Asia/Karachi

The place list is: Abbottabad, Arifwala, Attock, Bahawalnagar, Bahawalpur, Bhakkar, Burewala, Chakbeli Khan, Chakwal, Chiniot, Daska, Dera Ghazi Khan, Dunyapur, Faisalabad, Gadap, Gilgit, Gujranwala, Gujrat, Gwadar, Hyderabad, Isa Khel, Islamabad, Jauharabad, Jhang, Jhelum, Kahuta, Karachi, Kasur, Khairpur, Khanewal, Khanpur, Kharian, Kot Addu, Lahore, Larkana, Layyah, Lodhran, Loralai, Malir, Mandi Bahauddin, Mansehra, Mingora, Mirpur Khas, Mithi, Multan, Murree, Muzaffarabad, Muzaffargarh, Nankana Sahib, Narowal, Nawabshah, Okara, Pakpattan, Pasrur, Pattoki, Peshawar, Pindi Bhattian, Pirmahal, Quetta, Rahim Yar Khan, Raiwind, Rawalakot, Rawalpindi, Rojhan, Sadiqabad, Sahiwal, Sambrial, Sargodha, Sehwan, Sheikhupura, Shikarpur, Sialkot, Skardu, Sukkur, Taxila, Vehari, Zafarwal.

Every station, provider, licence, hour count, and date range is listed in [DATASETS.md](DATASETS.md) and in the app’s coverage table.

Places without a monitor in this archive are not shown.

## Lahore reference results

Location 8664, US Diplomatic Post: Lahore, StateAir Lahore. The Explorer licence field was null when checked.

- 1,909 daily files, 44,516 raw rows, 8,107 negative or sentinel values removed
- 36,409 valid hourly PM2.5 values, 2019-05-23 03:00 to 2025-02-18 18:00
- Median hourly PM2.5: 81.3 µg/m³
- Mean hourly PM2.5: 129.83 µg/m³
- Highest hour: 974.0 µg/m³
- Complete days: 1,466
- Peak hour by median: 07:00, median 111.0 µg/m³ across 1,528 readings
- Peak month by median daily mean: December, 257.67 µg/m³ across 138 complete days
- Season median daily means: winter 207.88 (417 days), spring 70.62 (269), monsoon 54.15 (510), autumn 155.86 (270)

On the 838 complete days shared by Lahore 8664, Karachi 8156, and Islamabad 8634 (2019-05-23 to 2025-02-16), the median of daily means was 82.23 µg/m³ in Lahore, 32.44 µg/m³ in Karachi, and 37.89 µg/m³ in Islamabad.

## Innovation: day-ahead forecast and spike watch

The contribution is a ridge regression that predicts Lahore PM2.5 24 hours ahead, plus a spike flag when that forecast is at least 150 µg/m³. The 150 threshold is a watch rule for this project. It is not an official advisory.

For each hour, the model uses the current PM2.5, the previous three hours, the value 24 hours earlier, the trailing 24-hour mean including the current hour, and calendar values for the target hour, month, and weekday. The ridge penalty was chosen on 2023 hours only. The model was refit on hours before 2024 and scored on hours from 2024-01-01 onward.

Held-out day-ahead score, 4,953 hours from 2024-01-01 to 2025-02-18:

| Method | MAE (µg/m³) | RMSE (µg/m³) | R² |
|---|---:|---:|---:|
| Ridge forecast | 54.147 | 83.755 | 0.5955 |
| Persistence | 60.985 | 97.802 | 0.4484 |
| Month-hour climatology | 66.769 | 106.151 | 0.3502 |

MAE skill versus persistence is 11.21%. On a 24-hour horizon, persistence and “same hour yesterday” are the same baseline.

Spike watch on the same held-out hours, 2,306 hours at or above 150 µg/m³: precision 0.8356, recall 0.9016, F1 0.8673. Persistence F1 is 0.8473.

A next-hour check is included because it shows the limit of the method: ridge MAE 23.502 µg/m³ versus persistence 23.553 µg/m³, skill 0.22%. Next-hour PM2.5 is already highly correlated with the current hour, so the day-ahead score is the useful test.

A second comparison, winter median minus monsoon median, is shown only for stations with at least 30 complete days in both seasons.

## How to run

```bash
python3 -m pip install -r requirements.txt
npm install
npm run dev
```

The historical charts read the JSON files already in `public/data`. The latest-readings panel calls `/api/latest-pm25`, which fetches AirGradient’s public Pakistan CSV on the server and returns the reported values. `npm run dev` and `npm run preview` serve that same path locally. To rebuild the historical JSON files from the archive:

```bash
python3 scripts/discover_pakistan.py
python3 scripts/fetch_explorer_metadata.py
python3 scripts/download_openaq.py
python3 scripts/build_artifacts.py
```

Discovery scans the whole OpenAQ archive and takes a while. The committed JSON is enough to run the app. The raw daily downloads are not included in the repository.

```bash
npm test
npm run build
```

## Vercel

This is a Vite site with one serverless function. Use these settings:

- Framework preset: Vite
- Install command: `npm install`
- Build command: `npm run build`
- Output directory: `dist`
- Root directory: repository root

`vercel.json` sets the same framework, install, build, and output values. The committed JSON in `public/data` is copied into the build, so the historical charts do not need the raw archive. Opening the page also calls `/api/latest-pm25`. That function fetches [AirGradient’s public Pakistan CSV](https://www.airgradient.com/api/air-quality/export?path=%2Fmap%2Fpakistan) because the export does not send a CORS header that would let the browser download it directly. The function returns only reported, licensed PM2.5 rows. It does not estimate a value for a place with no monitor.

If the live Vercel project is connected to this GitHub repository, a merge to `main` deploys the new page and function. If the project was uploaded without a Git connection, the live site stays on the previous static snapshot until someone redeploys.

## Limitations

- Most stations are low-cost sensors. They are labelled separately from the reference monitors.
- Low-cost sensors can drift, and some location IDs change coordinates. Eight location IDs jump by more than 40 km.
- The Lahore, Karachi, and Islamabad diplomatic and AirNow reference series used here end in 2025. Later values come from other monitors.
- 1,213 OpenAQ archive locations had no usable coordinates, so they could not be placed in Pakistan or anywhere else.
- Eleven older stations remain in the archive, but their Explorer pages returned 404, so provider and licence are not listed.
- The forecast is for the Lahore reference monitor only. It is not a forecast for every town.
- Readings are preliminary archive values. They are not an official advisory.
- The latest-readings panel shows AirGradient’s latest validated outdoor PM2.5 for monitors that reported within six hours. Those monitors are mostly low-cost sensors, they are not the same list as the OpenAQ archive extract, and a missing monitor is not filled in. AirGradient rows that list CC BY-SA 4.0, and SensorCommunity rows that list DbCL v1.0, keep those licences. Attribution: Data provided by [AirGradient](https://www.airgradient.com).

## Licence

Code is MIT licensed. See [LICENSE](LICENSE). Measurement licences stay with the providers listed in [DATASETS.md](DATASETS.md). Latest reported readings keep the licence named on each AirGradient export row.

## Topics

See [TOPICS.txt](TOPICS.txt).
