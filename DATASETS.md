# Datasets

Collected on 2026-12-23.

This project uses measured air-quality files only. A Pakistani city, town, or village is included only when a monitor in the OpenAQ public archive reported measurements whose coordinates fall in Pakistan. Places with no monitor are not listed, and no reading is estimated or interpolated for them.

## Primary measurements

- Source: OpenAQ public S3 archive
- Archive: https://registry.opendata.aws/openaq/
- File layout and columns: https://docs.openaq.org/aws/about
- Bucket: https://openaq-data-archive.s3.amazonaws.com/
- Why the archive: the OpenAQ v3 API returned HTTP 401 without an API key on 2026-12-23. API versions 1 and 2 are retired.
- Collection date: 2026-12-23
- Files downloaded: 124,319 daily `csv.gz` files for 507 location IDs
- Raw rows read: 8,866,623
- Negative or sentinel values removed: 29,416
- Valid hourly PM2.5 values after cleaning: 2,501,126
- Overall hourly span: 2019-05-23 to 2026-12-21, Asia/Karachi

Each daily file is named `location-{id}-{YYYYMMDD}.csv.gz` and contains `location_id`, `sensors_id`, `location`, `datetime`, `lat`, `lon`, `parameter`, `units`, and `value`.

OpenAQ redistributes provider data. The licence for each station is the licence shown on that station’s OpenAQ Explorer page on 2026-12-23, when the page was available:

- CC BY 4.0: 489 stations, mainly AirGradient and Hawanama / Pakistan Air Quality Initiative
- US Public Domain: 3 AirNow stations (Peshawar 8088, Karachi 8156, Islamabad 233470)
- CC0 1.0: 2 Clarity stations
- Not listed on OpenAQ Explorer: 13 stations. Locations 8664 (StateAir Lahore) and 8634 (StateAir Islamabad) had a null licence field. Eleven older location IDs returned HTTP 404 on Explorer, so their provider and licence are recorded as not listed.

Credit the provider named in the location table. CC BY 4.0 requires attribution.

## How Pakistani locations were found

1. Every location prefix in the OpenAQ S3 archive was listed: 56,923 location IDs.
2. A sample file was downloaded for each ID. 1,213 locations had no usable coordinates and could not be placed.
3. A location was kept when a sample coordinate fell inside the geoBoundaries Pakistan ADM0 outline, or when the coordinate sat on the Karachi coast and the downloaded file named Karachi. Five Karachi coastal stations sit just outside that outline and were kept for that reason.
4. Stations just across the boundary in Indian-administered Jammu and Kashmir, including Suchetgarh and Poonch, were not included.
5. Explorer metadata was then read for provider, owner, and licence.

Boundary source: geoBoundaries gbOpen PAK ADM0, OpenStreetMap / Wambacher, Open Data Commons Open Database License 1.0. https://www.geoboundaries.org/

The place label used for browsing is not a second measurement. It comes from the Explorer locality when that locality is Lahore or Islamabad for the diplomatic posts, otherwise from a place name in the station name when the monitor is within 35 km of that place, otherwise from the nearest listed place within 30 km. The station name and coordinates remain the measurement location.

## Other sources checked and not used as measurements

- Hawanama live API, https://hawanama-152782825429.asia-south1.run.app/api/v1/openaq/locations : reachable, and the about page states CC BY 4.0. The measurements endpoint returned recent rows and did not honour the date filters tried on 2026-12-23, so it was not used as the historical archive. Hawanama stations that are already in the OpenAQ archive are included from OpenAQ.
- Hawanama PM2.5 estimate maps are model estimates, not monitor readings, and are not used.
- Third-party GitHub location lists were used only as a cross-check. Station identity, coordinates, and values come from the downloaded OpenAQ files. One example: location 4515644 is named F-7 Islamabad on Explorer, but its early archive files are DHA Karachi and later files are F-7 Islamabad.

## Cleaning

- Drop rows whose timestamp or value does not parse.
- Drop negative values, including the −999 missing sentinel.
- Drop duplicate sensor timestamps, keeping the last row.
- Hourly value: mean of raw readings in each Asia/Karachi hour.
- Daily mean: used only when at least 18 valid hours are present.
- A location ID whose coordinates jump by more than 40 km is flagged as moved. Eight location IDs have such a jump.

## Reference monitors

| City | OpenAQ ID | Provider | Licence | Valid PM2.5 hours | First hour | Last hour |
|---|---:|---|---|---:|---|---|
| Lahore | 8664 | StateAir Lahore | Not listed on OpenAQ Explorer | 36,409 | 2019-05-23 03:00 | 2025-02-18 18:00 |
| Karachi | 8156 | AirNow | US Public Domain | 35,202 | 2019-05-23 03:00 | 2025-03-04 17:00 |
| Islamabad | 8634 | StateAir Islamabad | Not listed on OpenAQ Explorer | 31,141 | 2019-05-23 03:00 | 2025-03-04 17:00 |
| Peshawar | 8088 | AirNow | US Public Domain | 38,329 | 2019-06-16 05:00 | 2025-03-25 00:00 |
| Islamabad, later monitor | 233470 | AirNow | US Public Domain | 26,708 | 2021-08-26 19:00 | 2026-02-16 18:00 |

Lahore reference files: 1,909. Raw rows: 44,516. Negative or sentinel rows removed: 8,107.

## Every included location

77 place labels, 507 monitors. Hours below are valid hourly PM2.5 counts after cleaning. Dates are Asia/Karachi calendar dates of the first and last valid hour.

| Place | Station | OpenAQ ID | Provider | Licence | Valid PM2.5 hours | First hour | Last hour |
|---|---|---:|---|---|---:|---|---|
| Abbottabad | Abbottabad A Mangal | 6135371 | Hawanama | CC BY 4.0 | 6469 | 2025-11-18 | 2026-12-21 |
| Abbottabad | Abbottabad Thanda Chowa A | 6135285 | Hawanama | CC BY 4.0 | 2792 | 2025-11-18 | 2026-12-19 |
| Abbottabad | WWF-Pakistan Abbotabad | 6135325 | Hawanama | CC BY 4.0 | 448 | 2025-11-18 | 2026-12-20 |
| Abbottabad | WWF-Pakistan Nathiagali | 6135494 | Hawanama | CC BY 4.0 | 976 | 2025-11-22 | 2026-06-15 |
| Arifwala | Arifwala B | 6318821 | Hawanama | CC BY 4.0 | 4880 | 2026-04-23 | 2026-12-21 |
| Attock | Deputy Commissioner Office  | 6551705 | AirGradient | CC BY 4.0 | 196 | 2026-10-27 | 2026-11-19 |
| Bahawalnagar |  Quraish colony opposite ideal public school | 6551432 | AirGradient | CC BY 4.0 | 905 | 2026-10-07 | 2026-11-19 |
| Bahawalnagar | Irrigation Officers Colony Office | 6551544 | AirGradient | CC BY 4.0 | 597 | 2026-10-15 | 2026-11-19 |
| Bahawalpur | 3 Marla, Islamia colony | 4814288 | AirGradient | CC BY 4.0 | 459 | 2025-06-21 | 2025-07-11 |
| Bahawalpur | Bahawalpur B | 6318837 | Hawanama | CC BY 4.0 | 4842 | 2026-04-23 | 2026-12-21 |
| Bahawalpur | Bahawalpur Sadiq Colony B | 6318818 | Hawanama | CC BY 4.0 | 1856 | 2026-04-23 | 2026-08-01 |
| Bahawalpur | Commissioner Office | 4791923 | AirGradient | CC BY 4.0 | 6890 | 2025-06-19 | 2026-12-05 |
| Bahawalpur | Commissioner Office | 6135480 | Hawanama | CC BY 4.0 | 1928 | 2025-11-19 | 2026-12-05 |
| Bahawalpur | DD office of Forest Department | 4802678 | AirGradient | CC BY 4.0 | 3935 | 2025-06-20 | 2026-12-05 |
| Bahawalpur | DD office of Forest Department | 6135484 | Hawanama | CC BY 4.0 | 1623 | 2025-12-01 | 2026-12-05 |
| Bahawalpur | DHA Bahawalpur | 6150964 | AirGradient | CC BY 4.0 | 3789 | 2025-12-04 | 2026-05-16 |
| Bahawalpur | District council Office | 4792428 | AirGradient | CC BY 4.0 | 6406 | 2025-06-19 | 2026-12-05 |
| Bahawalpur | Excise and Taxation Office | 4803719 | AirGradient | CC BY 4.0 | 5769 | 2025-06-20 | 2026-12-05 |
| Bahawalpur | Forest Office | 4802178 | AirGradient | CC BY 4.0 | 5352 | 2025-06-20 | 2026-09-11 |
| Bahawalpur | House#E/21 B,Khayaban Ali Housing scheme | 6135487 | Hawanama | CC BY 4.0 | 502 | 2025-11-19 | 2026-07-21 |
| Bahawalpur | House#E/21 B,Khayaban Ali Housing scheme  | 4782810 | AirGradient | CC BY 4.0 | 7516 | 2025-06-18 | 2026-07-21 |
| Bahawalpur | Islamia Colony  | 5311872 | AirGradient | CC BY 4.0 | 6281 | 2025-08-04 | 2026-12-05 |
| Bahawalpur | Khakwani colony near Darbar Mahel | 4816826 | AirGradient | CC BY 4.0 | 4747 | 2025-06-21 | 2026-06-29 |
| Bahawalpur | Khakwani colony near Darbar Mahel | 6135434 | Hawanama | CC BY 4.0 | 1071 | 2025-11-20 | 2026-06-29 |
| Bahawalpur | Municipal Office | 4804768 | AirGradient | CC BY 4.0 | 4356 | 2025-06-20 | 2026-09-11 |
| Bahawalpur | Naqash febrics, Melaad Chock | 4814172 | AirGradient | CC BY 4.0 | 5267 | 2025-06-21 | 2026-12-05 |
| Bahawalpur | Naqash febrics, Melaad Chock | 6135515 | Hawanama | CC BY 4.0 | 953 | 2025-11-25 | 2026-12-05 |
| Bahawalpur | PHA Bahawalpur | 4790880 | AirGradient | CC BY 4.0 | 9344 | 2025-06-19 | 2026-09-19 |
| Bahawalpur | Public health engineering department | 4804766 | AirGradient | CC BY 4.0 | 9422 | 2025-06-20 | 2026-12-05 |
| Bahawalpur | Public health engineering department | 6135491 | Hawanama | CC BY 4.0 | 3294 | 2025-11-19 | 2026-12-05 |
| Bahawalpur | Punjab Small Industries Corporation | 4805270 | AirGradient | CC BY 4.0 | 9062 | 2025-06-20 | 2026-12-02 |
| Bahawalpur | Quaid-e-Azam Solar Power 100MWp | 6135292 | Hawanama | CC BY 4.0 | 8871 | 2025-11-18 | 2026-12-21 |
| Bahawalpur | Wheat Section RARI office | 4793474 | AirGradient | CC BY 4.0 | 10649 | 2025-06-19 | 2026-11-09 |
| Bahawalpur | Yousaf Garden near Qatalmara Road | 4814248 | AirGradient | CC BY 4.0 | 7674 | 2025-06-21 | 2026-11-18 |
| Bahawalpur | Yousaf Garden near Qatalmara Road | 6135337 | Hawanama | CC BY 4.0 | 1745 | 2025-11-18 | 2026-11-18 |
| Bhakkar | G.C.T Bhakkar | 6551905 | AirGradient | CC BY 4.0 | 139 | 2026-11-04 | 2026-11-19 |
| Burewala | Burewala Nehar Bunglow Rd B | 6318830 | Hawanama | CC BY 4.0 | 3421 | 2026-04-23 | 2026-10-29 |
| Chakbeli Khan | Chakbeli Khan, Rawalpindi | 6135322 | Hawanama | CC BY 4.0 | 7107 | 2025-11-18 | 2026-12-18 |
| Chakwal | Rehmanabad Bhaun village,Chakwal | 6551911 | AirGradient | CC BY 4.0 | 267 | 2026-11-04 | 2026-11-19 |
| Chiniot | EPA Office Chiniot  | 6552052 | AirGradient | CC BY 4.0 | 143 | 2026-11-13 | 2026-11-19 |
| Chiniot | Govt Al Islah High School  | 6552025 | AirGradient | CC BY 4.0 | 139 | 2026-11-12 | 2026-11-19 |
| Daska | Ac Office Daska | 4801603 | AirGradient | CC BY 4.0 | 5300 | 2025-06-20 | 2026-07-06 |
| Daska | Ac Office Daska | 6135471 | Hawanama | CC BY 4.0 | 923 | 2025-11-20 | 2026-07-06 |
| Dera Ghazi Khan | Dera Ghazi Khan Civil Lines B | 6318827 | Hawanama | CC BY 4.0 | 3911 | 2026-04-23 | 2026-12-21 |
| Dera Ghazi Khan | Dera Ghazi Khan Jampur Rd B | 6318836 | Hawanama | CC BY 4.0 | 3148 | 2026-04-23 | 2026-12-21 |
| Dera Ghazi Khan | Divisional Public School and College, DG Khan | 6135973 | AirGradient | CC BY 4.0 | 5639 | 2025-11-19 | 2026-11-25 |
| Dunyapur | Dunyapur  | 6551565 | AirGradient | CC BY 4.0 | 692 | 2026-10-16 | 2026-11-17 |
| Faisalabad | Amin town | 4837166 | AirGradient | CC BY 4.0 | 7431 | 2025-06-23 | 2026-07-11 |
| Faisalabad | Ayub Agriculture Research Institute | 4854007 | AirGradient | CC BY 4.0 | 5996 | 2025-06-25 | 2026-12-04 |
| Faisalabad | Faisalabad Chamber of commerce | 4838124 | AirGradient | CC BY 4.0 | 6 | 2025-06-23 | 2025-06-23 |
| Faisalabad | Faisalabad Chamber of Commerce  | 4866055 | AirGradient | CC BY 4.0 | 7451 | 2025-06-26 | 2026-09-18 |
| Faisalabad | Faisalabad Civil Lines B | 6346777 | Hawanama | CC BY 4.0 | 3396 | 2026-05-13 | 2026-11-10 |
| Faisalabad | Faisalabad Gatwala Canal Rd A | 6318823 | Hawanama | CC BY 4.0 | 3215 | 2026-04-23 | 2026-11-10 |
| Faisalabad | Faisalabad People’s Colony B | 6318819 | Hawanama | CC BY 4.0 | 1055 | 2026-04-23 | 2026-06-12 |
| Faisalabad | Faisalabad Raza Garden B | 6318850 | Hawanama | CC BY 4.0 | 2122 | 2026-04-23 | 2026-11-10 |
| Faisalabad | FDA-01 | 4837114 | AirGradient | CC BY 4.0 | 5128 | 2025-06-23 | 2026-11-30 |
| Faisalabad | FDA-02 | 4847175 | AirGradient | CC BY 4.0 | 8550 | 2025-06-24 | 2026-12-01 |
| Faisalabad | GC university | 4848174 | AirGradient | CC BY 4.0 | 7084 | 2025-06-24 | 2026-11-29 |
| Faisalabad | GC Women University  | 4834608 | AirGradient | CC BY 4.0 | 1 | 2025-06-23 | 2025-06-23 |
| Faisalabad | GC Women University  | 4876581 | AirGradient | CC BY 4.0 | 7627 | 2025-06-27 | 2026-06-12 |
| Faisalabad | Imdad Town, Manawala | 4875553 | AirGradient | CC BY 4.0 | 5347 | 2025-09-19 | 2026-05-20 |
| Faisalabad | K-Block Gulistan colony | 4845647 | AirGradient | CC BY 4.0 | 11498 | 2025-06-24 | 2026-12-05 |
| Faisalabad | Naimat colony | 4834565 | AirGradient | CC BY 4.0 | 9319 | 2025-06-23 | 2026-11-09 |
| Faisalabad | NFC Institute of Engineering  | 4867094 | AirGradient | CC BY 4.0 | 9523 | 2025-06-26 | 2026-10-19 |
| Faisalabad | people Colony, Small d Ground | 4877120 | AirGradient | CC BY 4.0 | 10116 | 2025-06-27 | 2026-12-05 |
| Faisalabad | PHA Office | 4837116 | AirGradient | CC BY 4.0 | 7944 | 2025-09-19 | 2026-11-06 |
| Faisalabad | Punjab Food Authority | 4854008 | AirGradient | CC BY 4.0 | 9440 | 2025-06-25 | 2026-11-29 |
| Faisalabad | Riphah International University | 4854514 | AirGradient | CC BY 4.0 | 10394 | 2025-06-25 | 2026-11-07 |
| Faisalabad | Riphah International University | 6135456 | Hawanama | CC BY 4.0 | 3238 | 2025-11-25 | 2026-11-07 |
| Faisalabad | University of Agriculture  | 4865063 | AirGradient | CC BY 4.0 | 8830 | 2025-06-26 | 2026-11-29 |
| Faisalabad | University of Education | 6135511 | Hawanama | CC BY 4.0 | 774 | 2025-11-27 | 2026-12-04 |
| Faisalabad | University of Education  | 4852891 | AirGradient | CC BY 4.0 | 3971 | 2025-06-25 | 2026-12-04 |
| Faisalabad | University Town | 4847174 | AirGradient | CC BY 4.0 | 8974 | 2025-06-24 | 2026-12-05 |
| Faisalabad | WASA OFFICE  | 4846143 | AirGradient | CC BY 4.0 | 3558 | 2025-06-24 | 2026-09-14 |
| Faisalabad | Wwf | 6135465 | Hawanama | CC BY 4.0 | 45 | 2025-11-19 | 2025-11-25 |
| Faisalabad | WWF-01 PU EpicAir | 6098527 | AirGradient | CC BY 4.0 | 9764 | 2025-10-17 | 2026-12-21 |
| Faisalabad | WWF-02 PU EpicAir | 6101815 | AirGradient | CC BY 4.0 | 8558 | 2025-10-20 | 2026-11-04 |
| Faisalabad | WWF-03 IQ Air | 6135501 | Hawanama | CC BY 4.0 | 9 | 2025-11-19 | 2025-11-20 |
| Faisalabad | WWF-03 PU EpicAir | 6098269 | AirGradient | CC BY 4.0 | 7562 | 2025-10-17 | 2026-11-11 |
| Faisalabad | WWF-04 IQ Air | 6135492 | Hawanama | CC BY 4.0 | 51 | 2025-11-19 | 2025-11-25 |
| Faisalabad | WWF-04 PU EpicAir | 6098490 | AirGradient | CC BY 4.0 | 8984 | 2025-10-17 | 2026-11-10 |
| Faisalabad | WWF-05 PU EpicAir | 6101816 | AirGradient | CC BY 4.0 | 8017 | 2025-10-20 | 2026-11-11 |
| Faisalabad | WWF-05 PU EpicAir | 6135429 | Hawanama | CC BY 4.0 | 1594 | 2025-11-20 | 2026-11-11 |
| Faisalabad | WWF-06 PU EpicAir | 6106468 | AirGradient | CC BY 4.0 | 7726 | 2025-10-24 | 2026-11-05 |
| Faisalabad | WWF-06 PU EpicAir | 6135530 | Hawanama | CC BY 4.0 | 23 | 2025-12-06 | 2025-12-09 |
| Faisalabad | WWF-07 PU EpicAir | 6122104 | AirGradient | CC BY 4.0 | 6578 | 2025-11-07 | 2026-11-09 |
| Faisalabad | WWF-08 PU EpicAir | 6122105 | AirGradient | CC BY 4.0 | 5353 | 2025-11-07 | 2026-11-10 |
| Faisalabad | WWF-10 PU EpicAir | 6114241 | AirGradient | CC BY 4.0 | 8929 | 2025-10-31 | 2026-12-21 |
| Gadap | HANDS Gadap Town KHI | 6346775 | Hawanama | CC BY 4.0 | 1760 | 2026-05-13 | 2026-12-01 |
| Gadap | HANDS Head-office | 6135439 | Hawanama | CC BY 4.0 | 1269 | 2025-12-02 | 2026-05-06 |
| Gilgit | Mamti Mahalla Gilgit | 6346784 | Hawanama | CC BY 4.0 | 272 | 2026-05-13 | 2026-06-05 |
| Gilgit | Mashahoor Chowk Gilgit | 6346776 | Hawanama | CC BY 4.0 | 504 | 2026-05-13 | 2026-07-03 |
| Gujranwala | Allama Iqbal Open University Grw | 4854009 | AirGradient | CC BY 4.0 | 12388 | 2025-06-25 | 2026-12-05 |
| Gujranwala | Bureau Of Statistics, Punjab | 4846142 | AirGradient | CC BY 4.0 | 8618 | 2025-06-24 | 2026-12-05 |
| Gujranwala | Commisioner Office | 4848175 | AirGradient | CC BY 4.0 | 5603 | 2025-06-24 | 2026-12-05 |
| Gujranwala | Dc Office  | 4849914 | AirGradient | CC BY 4.0 | 5181 | 2025-06-24 | 2026-12-05 |
| Gujranwala | Elite college management science satellite town | 4837112 | AirGradient | CC BY 4.0 | 1709 | 2025-06-23 | 2026-11-25 |
| Gujranwala | GDA OFFICE | 4847176 | AirGradient | CC BY 4.0 | 8585 | 2025-06-24 | 2026-08-03 |
| Gujranwala | Gift University | 4837115 | AirGradient | CC BY 4.0 | 10850 | 2025-06-23 | 2026-11-30 |
| Gujranwala | Gift University | 6135452 | Hawanama | CC BY 4.0 | 3152 | 2025-11-28 | 2026-11-30 |
| Gujranwala | Gujranwala Cantt B | 6318843 | Hawanama | CC BY 4.0 | 4481 | 2026-04-23 | 2026-12-21 |
| Gujranwala | Gujranwala SFL | 6135303 | Hawanama | CC BY 4.0 | 7537 | 2025-11-18 | 2026-12-21 |
| Gujranwala | IAS Grw | 4854513 | AirGradient | CC BY 4.0 | 7022 | 2025-06-25 | 2026-12-05 |
| Gujranwala | IAS Grw | 6135447 | Hawanama | CC BY 4.0 | 1534 | 2025-11-29 | 2026-12-05 |
| Gujranwala | MC Office Grw | 4855551 | AirGradient | CC BY 4.0 | 9790 | 2025-06-25 | 2026-11-16 |
| Gujranwala | PHA , Gulshan Iqbal Park | 4837165 | AirGradient | CC BY 4.0 | 6872 | 2025-06-23 | 2026-06-13 |
| Gujranwala | TCS Gujrawala | 6346786 | Hawanama | CC BY 4.0 | 3302 | 2026-05-13 | 2026-11-04 |
| Gujranwala | university of punjab grw | 4855550 | AirGradient | CC BY 4.0 | 6959 | 2025-06-25 | 2026-12-02 |
| Gujranwala | university of punjab grw | 6135430 | Hawanama | CC BY 4.0 | 2105 | 2025-11-20 | 2026-12-02 |
| Gujranwala | WASA Head Office Grw | 4847674 | AirGradient | CC BY 4.0 | 4010 | 2025-06-24 | 2026-12-05 |
| Gujranwala | Wasa office Model Town | 4845646 | AirGradient | CC BY 4.0 | 6432 | 2025-06-24 | 2026-12-05 |
| Gujrat | Gujrat GT Road B | 6318820 | Hawanama | CC BY 4.0 | 4701 | 2026-04-23 | 2026-12-21 |
| Gujrat | Gujrat Model Town B | 6318846 | Hawanama | CC BY 4.0 | 2157 | 2026-04-23 | 2026-12-21 |
| Gujrat | Opposite Zahoor Elahi Stadium, Gujrat | 6551415 | AirGradient | CC BY 4.0 | 985 | 2026-10-06 | 2026-11-19 |
| Gujrat | WASA Chenab Orchard | 6551678 | AirGradient | CC BY 4.0 | 545 | 2026-10-26 | 2026-11-19 |
| Gwadar | Deputy Commissioner Office, Gwadar | 6142023 | AirGradient | CC BY 4.0 | 7622 | 2025-11-25 | 2026-12-21 |
| Hyderabad | Dawlance Factory (URIL) Hyderabad | 6135361 | Hawanama | CC BY 4.0 | 8998 | 2025-11-18 | 2026-12-21 |
| Hyderabad | G3 Engineering Consultancy, Hyderabad | 4889110 | AirGradient | CC BY 4.0 | 10744 | 2025-06-28 | 2026-11-10 |
| Hyderabad | Talpur House, Latifabad, Hyderabad | 4897485 | AirGradient | CC BY 4.0 | 9261 | 2025-06-29 | 2026-11-13 |
| Hyderabad | Talpur House, Latifabad, Hyderabad | 6135427 | Hawanama | CC BY 4.0 | 2709 | 2025-11-19 | 2026-11-13 |
| Isa Khel | Qurtuba Model School Trag | 6551535 | AirGradient | CC BY 4.0 | 857 | 2026-10-14 | 2026-11-19 |
| Islamabad | Buraq integrated solutions | 4296966 | AirGradient | CC BY 4.0 | 14 | 2025-05-06 | 2025-05-17 |
| Islamabad | Central | 6509913 | AirGradient | CC BY 4.0 | 925 | 2026-08-27 | 2026-10-08 |
| Islamabad | DC office  | 5371016 | AirGradient | CC BY 4.0 | 220 | 2025-08-09 | 2025-08-25 |
| Islamabad | DC Office Sialkot | 5325356 | AirGradient | CC BY 4.0 | 7111 | 2025-08-05 | 2026-12-05 |
| Islamabad | District Health Authority | 4616262 | AirGradient | CC BY 4.0 | 5695 | 2025-06-04 | 2026-11-16 |
| Islamabad | E11/4 Sector Islamabad | 4568424 | AirGradient | CC BY 4.0 | 13198 | 2025-05-30 | 2026-12-05 |
| Islamabad | F-7, Islamabad | 4515644 | AirGradient | CC BY 4.0 | 6829 | 2025-05-24 | 2026-12-21 |
| Islamabad | F7-2, Street 20 | 6135338 | Hawanama | CC BY 4.0 | 2838 | 2025-11-18 | 2026-04-17 |
| Islamabad | Fair Finance Pakistan Islamabad | 6135514 | Hawanama | CC BY 4.0 | 1512 | 2025-11-19 | 2026-04-15 |
| Islamabad | Govt. Graduate College, Asghar Mall, | 4884063 | AirGradient | CC BY 4.0 | 9829 | 2025-06-28 | 2026-12-05 |
| Islamabad | Gulberg Greens Isb | 6509912 | AirGradient | CC BY 4.0 | 1709 | 2026-08-27 | 2026-12-18 |
| Islamabad | house street22 e7 | 6135345 | Hawanama | CC BY 4.0 | 5325 | 2025-11-18 | 2026-07-11 |
| Islamabad | Islamabad | 233470 | AirNow | US Public Domain | 26708 | 2021-08-26 | 2026-02-16 |
| Islamabad | Islamabad H11 A | 6135332 | Hawanama | CC BY 4.0 | 7454 | 2025-11-18 | 2026-12-21 |
| Islamabad | Islamabad Station | 6135297 | Hawanama | CC BY 4.0 | 395 | 2025-11-18 | 2026-02-16 |
| Islamabad | Mughal Village, Islamabad (Zone 5) | 6135327 | Hawanama | CC BY 4.0 | 2588 | 2025-11-18 | 2026-12-21 |
| Islamabad | North | 6505270 | AirGradient | CC BY 4.0 | 191 | 2026-08-25 | 2026-09-12 |
| Islamabad | Park Road F-8/1 Sector Islamabad | 4608422 | AirGradient | CC BY 4.0 | 9611 | 2025-06-03 | 2026-12-01 |
| Islamabad | Public Health Engineering | 4567363 | AirGradient | CC BY 4.0 | 11036 | 2025-05-30 | 2026-12-05 |
| Islamabad | Punjab Food Authority | 4566426 | AirGradient | CC BY 4.0 | 9846 | 2025-05-30 | 2026-12-05 |
| Islamabad | Punjab Food Authority | 6135510 | Hawanama | CC BY 4.0 | 3358 | 2025-11-20 | 2026-12-05 |
| Islamabad | Social Welfare Department | 4565419 | AirGradient | CC BY 4.0 | 10348 | 2025-05-30 | 2026-12-05 |
| Islamabad | Street # 1, F-6/3 | 6135335 | Hawanama | CC BY 4.0 | 7651 | 2025-11-18 | 2026-12-21 |
| Islamabad | Street 8, Sector F-7/3, Islamabad | 6135304 | Hawanama | CC BY 4.0 | 9417 | 2025-11-18 | 2026-12-21 |
| Islamabad | US Diplomatic Post: Islamabad | 8634 | StateAir Islamabad | Not listed on OpenAQ Explorer | 31141 | 2019-05-23 | 2025-03-04 |
| Islamabad | WASA 2 (Sufaid tanki) | 4579733 | AirGradient | CC BY 4.0 | 10389 | 2025-05-31 | 2026-12-05 |
| Islamabad | WASA 2 (Sufaid tanki) | 6135529 | Hawanama | CC BY 4.0 | 3321 | 2025-11-25 | 2026-12-05 |
| Islamabad | Wasa 3, OHR Office  | 4556719 | AirGradient | CC BY 4.0 | 6983 | 2025-05-29 | 2026-12-05 |
| Jauharabad | TCS Joharabad | 6346768 | Hawanama | CC BY 4.0 | 58 | 2026-05-13 | 2026-05-15 |
| Jhang | Opposite Arqam girls high school gojra road jhang saddar | 6551521 | AirGradient | CC BY 4.0 | 685 | 2026-10-13 | 2026-11-18 |
| Jhang | TCS Jhang Jr. Branch | 6346769 | Hawanama | CC BY 4.0 | 3143 | 2026-05-13 | 2026-11-13 |
| Jhang | TCS Jhang Senior Campus | 6346778 | Hawanama | CC BY 4.0 | 4498 | 2026-05-13 | 2026-12-21 |
| Jhelum | Jehlum A | 6135512 | Hawanama | CC BY 4.0 | 44 | 2025-11-19 | 2025-12-11 |
| Jhelum | Jhelum B | 6318814 | Hawanama | CC BY 4.0 | 1249 | 2026-04-23 | 2026-12-19 |
| Jhelum | Mirza Hospital Jehlum | 6135346 | Hawanama | CC BY 4.0 | 3507 | 2025-11-18 | 2026-05-05 |
| Jhelum | PTC Jehlum | 6135312 | Hawanama | CC BY 4.0 | 3424 | 2025-11-18 | 2026-04-14 |
| Jhelum | PTC Jhelum GT Rd | 6318838 | Hawanama | CC BY 4.0 | 5138 | 2026-04-23 | 2026-12-21 |
| Kahuta | Govt Higher Secondary School Karore Kotli Sattian | 6131330 | AirGradient | CC BY 4.0 | 7020 | 2025-11-15 | 2026-12-21 |
| Karachi | Aga khan University Main Campus | 4837113 | AirGradient | CC BY 4.0 | 9450 | 2025-06-23 | 2026-10-24 |
| Karachi | Aga khan University Main Campus | 6135426 | Hawanama | CC BY 4.0 | 2733 | 2025-11-28 | 2026-10-24 |
| Karachi | Agha Khan University | 6135520 | Hawanama | CC BY 4.0 | 5 | 2025-11-20 | 2025-11-24 |
| Karachi | Agha Khan University IED | 4793983 | AirGradient | CC BY 4.0 | 4927 | 2025-06-19 | 2026-12-21 |
| Karachi | Aman Khan kaka khail | 4808325 | AirGradient | CC BY 4.0 | 6815 | 2025-06-20 | 2026-12-21 |
| Karachi | Bagh Ibn e Qasim | 4805271 | AirGradient | CC BY 4.0 | 9 | 2025-06-20 | 2025-06-21 |
| Karachi | CHS, Aga Khan University | 4906700 | AirGradient | CC BY 4.0 | 364 | 2025-06-30 | 2025-07-22 |
| Karachi | Clifton Block 1 C KHI | 6346780 | Hawanama | CC BY 4.0 | 4793 | 2026-05-13 | 2026-12-21 |
| Karachi | Climate Action Center | 4932783 | AirGradient | CC BY 4.0 | 11166 | 2025-07-02 | 2026-12-21 |
| Karachi | Climate Action Center | 6135472 | Hawanama | CC BY 4.0 | 3782 | 2025-11-25 | 2026-12-21 |
| Karachi | DG House DHA 5 | 4815820 | AirGradient | CC BY 4.0 | 5552 | 2025-06-21 | 2026-03-19 |
| Karachi | DG House DHA 5 | 6135463 | Hawanama | CC BY 4.0 | 235 | 2025-11-25 | 2026-03-19 |
| Karachi | G3 Engineering Consultants | 4814287 | AirGradient | CC BY 4.0 | 249 | 2025-06-21 | 2025-07-04 |
| Karachi | G3 Engineering Consultants karachi | 4985886 | AirGradient | CC BY 4.0 | 9787 | 2025-07-07 | 2026-12-21 |
| Karachi | Gulshan-e-Iqbal | 4804767 | AirGradient | CC BY 4.0 | 5055 | 2025-06-20 | 2026-12-21 |
| Karachi | HHS Clifton | 6318833 | Hawanama | CC BY 4.0 | 289 | 2026-04-23 | 2026-05-06 |
| Karachi | HHS IMC Jamshed Campus | 6318824 | Hawanama | CC BY 4.0 | 294 | 2026-04-23 | 2026-05-06 |
| Karachi | HHS Tariq Road karachi | 6318849 | Hawanama | CC BY 4.0 | 305 | 2026-04-23 | 2026-05-06 |
| Karachi | Jamshed Road C KHI | 6346782 | Hawanama | CC BY 4.0 | 684 | 2026-05-13 | 2026-06-12 |
| Karachi | Karachi | 8156 | AirNow | US Public Domain | 35202 | 2019-05-23 | 2025-03-04 |
| Karachi | Karachi Metropolitan corporation | 6551035 | Hawanama | CC BY 4.0 | 266 | 2026-11-04 | 2026-12-17 |
| Karachi | Karachi Metropolitan corporation  | 4803209 | AirGradient | CC BY 4.0 | 1545 | 2025-06-20 | 2026-12-18 |
| Karachi | Karachi, Pakistan | 1894633 | Clarity | CC0 1.0 | 2185 | 2023-11-28 | 2024-02-28 |
| Karachi | Kerry Freight Pakistan Pvt Ltd | 6135298 | Hawanama | CC BY 4.0 | 494 | 2025-11-18 | 2025-12-12 |
| Karachi | KMI_064-298628 | 288030 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 48 | 2023-10-03 | 2023-10-07 |
| Karachi | Korangi Sector 15 | 6135311 | Hawanama | CC BY 4.0 | 5077 | 2025-11-18 | 2026-12-20 |
| Karachi | Lyari Dream House | 5188633 | AirGradient | CC BY 4.0 | 2977 | 2025-07-24 | 2026-11-01 |
| Karachi | Maqsood Memon Clifton  | 6544882 | AirGradient | CC BY 4.0 | 2167 | 2026-09-17 | 2026-12-19 |
| Karachi | NED University City Campus | 4793473 | AirGradient | CC BY 4.0 | 4181 | 2025-06-19 | 2026-12-19 |
| Karachi | NED University City Campus | 6135314 | Hawanama | CC BY 4.0 | 98 | 2025-11-18 | 2026-08-17 |
| Karachi | Old Clifton Seven Towers | 6346779 | Hawanama | CC BY 4.0 | 3969 | 2026-05-13 | 2026-12-21 |
| Karachi | Orangi Pilot Project | 4847173 | AirGradient | CC BY 4.0 | 5856 | 2025-06-24 | 2026-12-16 |
| Karachi | PNEC Karachi-2404103 | 2434313 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 8 | 2024-03-11 | 2024-03-11 |
| Karachi | Solid waste Management  | 4986945 | AirGradient | CC BY 4.0 | 3 | 2025-07-07 | 2025-07-07 |
| Karachi | Solid waste Management  | 5417948 | AirGradient | CC BY 4.0 | 2706 | 2025-08-13 | 2026-10-24 |
| Karachi | Soomra Society, Scheme 33, Karachi | 3089895 | AirGradient | CC BY 4.0 | 101 | 2024-10-02 | 2024-10-25 |
| Karachi | Soomra Society, Scheme 33, Karachi | 3182341 | AirGradient | CC BY 4.0 | 59 | 2024-10-25 | 2024-10-28 |
| Karachi | Soomra Society, Scheme 33, Karachi | 3213801 | AirGradient | CC BY 4.0 | 85 | 2024-11-02 | 2024-11-07 |
| Karachi | Tariq Road C KHI | 6346773 | Hawanama | CC BY 4.0 | 4776 | 2026-05-13 | 2026-12-21 |
| Karachi | TDF MagnifiScience Centre | 6135449 | Hawanama | CC BY 4.0 | 5435 | 2026-04-09 | 2026-12-21 |
| Karachi | TIP City Office - LIH | 6318828 | Hawanama | CC BY 4.0 | 5069 | 2026-04-23 | 2026-12-21 |
| Karachi | TPL Insurance | 6135347 | Hawanama | CC BY 4.0 | 4612 | 2025-11-18 | 2026-08-31 |
| Karachi | Urban Resource Center | 4791924 | AirGradient | CC BY 4.0 | 11116 | 2025-06-19 | 2026-12-17 |
| Karachi | Urban Unit Karachi | 4838122 | AirGradient | CC BY 4.0 | 5042 | 2025-06-23 | 2026-12-19 |
| Karachi | Urban Unit Karachi | 6135442 | Hawanama | CC BY 4.0 | 761 | 2025-11-20 | 2026-12-20 |
| Karachi | WWF-Pakistan Karachi Office | 6135302 | Hawanama | CC BY 4.0 | 8381 | 2025-11-18 | 2026-12-18 |
| Karachi | Zafar Memon DHA | 4814327 | AirGradient | CC BY 4.0 | 10990 | 2025-06-21 | 2026-12-21 |
| Kasur | DC Office, Kasur | 4908792 | AirGradient | CC BY 4.0 | 7561 | 2025-06-30 | 2026-10-13 |
| Kasur | DC Office, Kasur | 6551522 | AirGradient | CC BY 4.0 | 172 | 2026-10-13 | 2026-12-05 |
| Kasur | Kasur B | 6318829 | Hawanama | CC BY 4.0 | 2955 | 2026-04-23 | 2026-12-20 |
| Kasur | NGS School, Kasur | 6551429 | AirGradient | CC BY 4.0 | 695 | 2026-10-07 | 2026-11-19 |
| Khairpur | BBUSTECH - Air Quality Monitoring Station | 6135461 | Hawanama | CC BY 4.0 | 8509 | 2025-11-19 | 2026-12-21 |
| Khairpur | Khairpur Special Economic Zone | 6552092 | AirGradient | CC BY 4.0 | 218 | 2026-11-16 | 2026-11-25 |
| Khanewal | Chak No. 108/15-L | 6135355 | Hawanama | CC BY 4.0 | 5731 | 2025-11-18 | 2026-11-20 |
| Khanewal | Khanewal B | 6318847 | Hawanama | CC BY 4.0 | 2951 | 2026-04-23 | 2026-11-19 |
| Khanpur | Gulshan e iqbal | 6551419 | AirGradient | CC BY 4.0 | 981 | 2026-10-06 | 2026-11-19 |
| Kharian | Kharian Cantt B (GT Rd) | 6318845 | Hawanama | CC BY 4.0 | 4645 | 2026-04-23 | 2026-12-21 |
| Kot Addu | Kot Adu KAPCO B | 6318834 | Hawanama | CC BY 4.0 | 5300 | 2026-04-23 | 2026-12-21 |
| Lahore |  Johar Town | 6552049 | AirGradient | CC BY 4.0 | 129 | 2026-11-13 | 2026-12-02 |
| Lahore | Abdullah Khokhar, House Johar Town | 6135528 | Hawanama | CC BY 4.0 | 19 | 2025-11-20 | 2025-12-25 |
| Lahore | AC OFFICE NISHTAR, GAJUMATA | 6135476 | Hawanama | CC BY 4.0 | 6 | 2025-11-20 | 2025-11-24 |
| Lahore | Aga Khan University City Campus | 6551847 | AirGradient | CC BY 4.0 | 898 | 2026-10-29 | 2026-12-06 |
| Lahore | Aitchison College (PakAirQuality)-932953 | 921870 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 91 | 2023-10-03 | 2024-03-11 |
| Lahore | Allama Iqbal Town B LHE | 6135360 | Hawanama | CC BY 4.0 | 6310 | 2025-11-18 | 2026-12-14 |
| Lahore | ARC, Lahore | 6125629 | AirGradient | CC BY 4.0 | 7395 | 2025-11-10 | 2026-12-05 |
| Lahore | Askari 10 | 6135306 | Hawanama | CC BY 4.0 | 9182 | 2025-11-18 | 2026-12-21 |
| Lahore | Assistant Commissioner Office, Allama Iqbal  | 4608421 | AirGradient | CC BY 4.0 | 547 | 2025-06-03 | 2025-08-01 |
| Lahore | B Block, Phase 5, DHA | 6135293 | Hawanama | CC BY 4.0 | 7018 | 2025-11-18 | 2026-12-21 |
| Lahore | BAM,  Civil Secretariat | 6135473 | Hawanama | CC BY 4.0 | 25 | 2025-11-20 | 2025-12-23 |
| Lahore | Barki, Lahore | 4515157 | AirGradient | CC BY 4.0 | 11279 | 2025-05-24 | 2026-12-21 |
| Lahore | Bedian Thethar Rd LHE | 6135289 | Hawanama | CC BY 4.0 | 6213 | 2025-11-18 | 2026-12-21 |
| Lahore | Brevzon-290243 | 279204 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 48 | 2023-10-03 | 2023-10-07 |
| Lahore | Burki Rd B LHE | 6135370 | Hawanama | CC BY 4.0 | 555 | 2025-11-18 | 2026-04-14 |
| Lahore | Burki Rd Paragon B LHE | 6318816 | Hawanama | CC BY 4.0 | 5211 | 2026-04-23 | 2026-12-21 |
| Lahore | Cantonment | 4698865 | AirGradient | CC BY 4.0 | 9182 | 2025-06-11 | 2026-11-22 |
| Lahore | CERP Office | 6135364 | Hawanama | CC BY 4.0 | 5579 | 2025-11-18 | 2026-12-21 |
| Lahore | Civil Secretariat | 4527035 | AirGradient | CC BY 4.0 | 9366 | 2025-05-26 | 2026-12-05 |
| Lahore | Climate Finance Pakistan (PakAirQuality) | 6135373 | Hawanama | CC BY 4.0 | 446 | 2025-11-18 | 2025-12-09 |
| Lahore | College Road | 4605119 | AirGradient | CC BY 4.0 | 10205 | 2025-06-02 | 2026-11-22 |
| Lahore | d83bda1b7edc | 6551675 | AirGradient | CC BY 4.0 | 1 | 2026-10-26 | 2026-10-26 |
| Lahore | DHA Phase 6 B LHE | 6318817 | Hawanama | CC BY 4.0 | 956 | 2026-04-23 | 2026-12-15 |
| Lahore | DHA Phase 8 Lahore | 6509914 | AirGradient | CC BY 4.0 | 643 | 2026-08-27 | 2026-10-01 |
| Lahore | Diamond Paint industries PVT LTD. | 6135349 | Hawanama | CC BY 4.0 | 8643 | 2025-11-18 | 2026-12-07 |
| Lahore | Ferozepur Rd A LHE | 6135326 | Hawanama | CC BY 4.0 | 6058 | 2025-11-18 | 2026-12-21 |
| Lahore | FF Pakistan | 6135316 | Hawanama | CC BY 4.0 | 287 | 2025-11-18 | 2026-03-05 |
| Lahore | FF Pakistan - 1 | 6135368 | Hawanama | CC BY 4.0 | 6327 | 2025-11-18 | 2026-08-26 |
| Lahore | FOOT & MOUTH DISEASE RESEARCH CENTRE | 4527306 | AirGradient | CC BY 4.0 | 11970 | 2025-05-26 | 2026-12-04 |
| Lahore | Forman Christian College & Chartered University | 4757305 | AirGradient | CC BY 4.0 | 11294 | 2025-06-16 | 2026-11-19 |
| Lahore | Gajju Matta (Kahna) | 4535267 | AirGradient | CC BY 4.0 | 4412 | 2025-05-27 | 2026-11-19 |
| Lahore | GENERATION Pvt ltd | 6135457 | Hawanama | CC BY 4.0 | 7540 | 2025-11-19 | 2026-12-21 |
| Lahore | Ghazi Road Interchange | 6135313 | Hawanama | CC BY 4.0 | 8462 | 2025-11-18 | 2026-12-21 |
| Lahore | Grand Charter School | 6135301 | Hawanama | CC BY 4.0 | 5298 | 2025-11-18 | 2026-08-05 |
| Lahore | Green Acres Extension (Pine Avenue Road)-3315193 | 3345258 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 10600 | 2025-01-01 | 2026-05-09 |
| Lahore | Gulberg III | 4618814 | AirGradient | CC BY 4.0 | 12437 | 2025-06-04 | 2026-11-26 |
| Lahore | Gurumangat Rd B LHE | 6135323 | Hawanama | CC BY 4.0 | 5404 | 2025-11-18 | 2026-12-19 |
| Lahore | HBFC Society, DHA Phase 5 (Hussainy House) | 4527402 | AirGradient | CC BY 4.0 | 11787 | 2025-05-26 | 2026-12-05 |
| Lahore | HC - Askari 10 | 6135348 | Hawanama | CC BY 4.0 | 8218 | 2025-11-18 | 2026-12-21 |
| Lahore | Hiking & Mountaineering Club GCU Lahore | 6135351 | Hawanama | CC BY 4.0 | 8137 | 2025-11-18 | 2026-12-21 |
| Lahore | Honda Gateway | 6135328 | Hawanama | CC BY 4.0 | 8665 | 2025-11-18 | 2026-12-21 |
| Lahore | Hunza - SAMA^Verte-2 | 6551924 | AirGradient | CC BY 4.0 | 6 | 2026-11-05 | 2026-11-06 |
| Lahore | Icchra Maqbool Rd LHE | 6346781 | Hawanama | CC BY 4.0 | 3619 | 2026-05-13 | 2026-12-21 |
| Lahore | IEEE, Punjab University, LHR | 4565933 | AirGradient | CC BY 4.0 | 11219 | 2025-05-30 | 2026-12-05 |
| Lahore | Johar Town | 4566427 | AirGradient | CC BY 4.0 | 4730 | 2025-05-30 | 2026-01-08 |
| Lahore | Johar Town B LHE | 6135377 | Hawanama | CC BY 4.0 | 6497 | 2025-11-18 | 2026-12-21 |
| Lahore | Kahna Hospital  | 4609353 | AirGradient | CC BY 4.0 | 10392 | 2025-06-03 | 2026-11-30 |
| Lahore | Kickstart MM Alam | 6135344 | Hawanama | CC BY 4.0 | 4411 | 2025-11-18 | 2026-12-15 |
| Lahore | Lahore | 1894641 | Clarity | CC0 1.0 | 18536 | 2023-11-28 | 2026-08-31 |
| Lahore | LAS Lahore | 6135329 | Hawanama | CC BY 4.0 | 8641 | 2025-11-18 | 2026-12-21 |
| Lahore | Learning Alliance Intl. DHA | 4527173 | AirGradient | CC BY 4.0 | 12681 | 2025-05-26 | 2026-12-05 |
| Lahore | Lums-WapdaTown-366129 | 355528 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 90 | 2023-10-03 | 2024-03-11 |
| Lahore | Model Town | 4568423 | AirGradient | CC BY 4.0 | 12378 | 2025-05-30 | 2026-12-05 |
| Lahore | Model Town A LHE | 6135320 | Hawanama | CC BY 4.0 | 6474 | 2025-11-18 | 2026-12-21 |
| Lahore | Model Town B LHE | 6135421 | Hawanama | CC BY 4.0 | 3151 | 2025-11-19 | 2026-12-21 |
| Lahore | Model Town Link Rd B LHE | 6318826 | Hawanama | CC BY 4.0 | 5467 | 2026-04-23 | 2026-12-21 |
| Lahore | Model Town, CD Ground | 6135507 | Hawanama | CC BY 4.0 | 4002 | 2025-11-20 | 2026-12-05 |
| Lahore | Muslim Town LHE B | 6318842 | Hawanama | CC BY 4.0 | 2943 | 2026-04-23 | 2026-12-21 |
| Lahore | NOVATEX Industry | 6552051 | AirGradient | CC BY 4.0 | 148 | 2026-11-13 | 2026-11-19 |
| Lahore | NPPMCL | 6135350 | Hawanama | CC BY 4.0 | 7389 | 2025-11-18 | 2026-10-15 |
| Lahore | Pak Arab | 4699919 | AirGradient | CC BY 4.0 | 7979 | 2025-09-19 | 2026-12-05 |
| Lahore | Pakistan Engineering Services (Pvt) Ltd. | 6135295 | Hawanama | CC BY 4.0 | 8931 | 2025-11-18 | 2026-12-21 |
| Lahore | Phase8-DHA | 6135366 | Hawanama | CC BY 4.0 | 4999 | 2025-11-18 | 2026-08-08 |
| Lahore | PU-ZA-1-RA-243145 | 230849 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 13 | 2023-10-03 | 2023-10-03 |
| Lahore | PU-ZA-10-VC-245676 | 233380 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 23 | 2022-05-27 | 2022-05-27 |
| Lahore | PurpleAir-Dev-Omer-289573 | 278534 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 162 | 2022-05-27 | 2024-03-11 |
| Lahore | QIE EMERGENCY SERVICE CENTER | 6551600 | AirGradient | CC BY 4.0 | 704 | 2026-10-20 | 2026-11-26 |
| Lahore | QIE Indus Plus Pvt. Ltd. | 6551611 | AirGradient | CC BY 4.0 | 561 | 2026-10-21 | 2026-11-19 |
| Lahore | Ravi Road | 4555745 | AirGradient | CC BY 4.0 | 9379 | 2025-05-29 | 2026-11-25 |
| Lahore | Rehmanpura  | 6472254 | AirGradient | CC BY 4.0 | 4 | 2026-08-03 | 2026-08-03 |
| Lahore | Revenue Employees Coop Housing Society | 6135319 | Hawanama | CC BY 4.0 | 8976 | 2025-11-18 | 2026-12-21 |
| Lahore | SAMA^Verte-1 | 6551896 | AirGradient | CC BY 4.0 | 173 | 2026-11-03 | 2026-11-12 |
| Lahore | Samanabad | 4700982 | AirGradient | CC BY 4.0 | 10611 | 2025-06-11 | 2026-11-24 |
| Lahore | Samanabad | 6135493 | Hawanama | CC BY 4.0 | 3170 | 2025-11-20 | 2026-11-24 |
| Lahore | Sandha Road | 4554729 | AirGradient | CC BY 4.0 | 9652 | 2025-05-29 | 2026-12-05 |
| Lahore | Scarsdale International School | 6135309 | Hawanama | CC BY 4.0 | 8486 | 2025-11-18 | 2026-12-21 |
| Lahore | service 1 | 6551671 | AirGradient | CC BY 4.0 | 1 | 2026-10-26 | 2026-10-26 |
| Lahore | Shadman Market B LHE | 6135324 | Hawanama | CC BY 4.0 | 6969 | 2025-11-18 | 2026-12-21 |
| Lahore | Shalimar Town | 4557686 | AirGradient | CC BY 4.0 | 4466 | 2025-05-29 | 2026-11-25 |
| Lahore | Sina NGO,  Machar Colony | 6551277 | AirGradient | CC BY 4.0 | 2 | 2026-09-26 | 2026-09-26 |
| Lahore | SOS Johar Town LHR | 6135496 | Hawanama | CC BY 4.0 | 84 | 2025-12-05 | 2025-12-10 |
| Lahore | Syed Maratib Ali Road | 6135336 | Hawanama | CC BY 4.0 | 8382 | 2025-11-18 | 2026-12-21 |
| Lahore | Tajpura | 6346785 | Hawanama | CC BY 4.0 | 3169 | 2026-05-13 | 2026-10-26 |
| Lahore | Test Device | 6093552 | AirGradient | CC BY 4.0 | 9 | 2025-10-13 | 2025-10-14 |
| Lahore | The Bank of Punjab, Head Office, BOP Tower, Gulberg III. | 6135466 | Hawanama | CC BY 4.0 | 6 | 2025-11-20 | 2025-11-24 |
| Lahore | The University of Lahore | 6135353 | Hawanama | CC BY 4.0 | 6193 | 2025-11-18 | 2026-12-21 |
| Lahore | Thokar Niaz Baig | 5371017 | AirGradient | CC BY 4.0 | 7972 | 2025-08-09 | 2026-11-25 |
| Lahore | Trinity School Lahore | 6135333 | Hawanama | CC BY 4.0 | 4282 | 2025-11-18 | 2026-12-21 |
| Lahore | Tufail Road near Rahat Bakery | 6135340 | Hawanama | CC BY 4.0 | 7144 | 2025-11-18 | 2026-12-21 |
| Lahore | University of Central Punjab | 6135330 | Hawanama | CC BY 4.0 | 9024 | 2025-11-18 | 2026-12-21 |
| Lahore | University of Management and Technology | 6135533 | Hawanama | CC BY 4.0 | 3063 | 2025-12-08 | 2026-12-21 |
| Lahore | Upper Mall Road LHR | 6318813 | Hawanama | CC BY 4.0 | 276 | 2026-04-23 | 2026-05-06 |
| Lahore | US Diplomatic Post: Lahore | 8664 | StateAir Lahore | Not listed on OpenAQ Explorer | 36409 | 2019-05-23 | 2025-02-18 |
| Lahore | Valancia Town Lahore | 6135458 | Hawanama | CC BY 4.0 | 3521 | 2025-11-25 | 2026-12-21 |
| Lahore | VTS | 6135357 | Hawanama | CC BY 4.0 | 8968 | 2025-11-18 | 2026-12-21 |
| Lahore | W.R | 6135356 | Hawanama | CC BY 4.0 | 4972 | 2025-11-18 | 2026-12-21 |
| Lahore | welkin | 6551674 | AirGradient | CC BY 4.0 | 1 | 2026-10-26 | 2026-10-26 |
| Lahore | welkinhitech.com  | 6551676 | AirGradient | CC BY 4.0 | 1 | 2026-10-26 | 2026-10-26 |
| Lahore | WWF-PAKISTAN | 6135318 | Hawanama | CC BY 4.0 | 4549 | 2025-11-18 | 2026-12-21 |
| Lahore | Yani Home | 6135299 | Hawanama | CC BY 4.0 | 8258 | 2025-11-18 | 2026-11-23 |
| Larkana | Sachal Colony Larkana | 6552015 | AirGradient | CC BY 4.0 | 549 | 2026-11-11 | 2026-12-21 |
| Layyah |  Housing colony  | 6551418 | AirGradient | CC BY 4.0 | 12 | 2026-10-06 | 2026-10-07 |
| Layyah | Wukla Colony | 6551417 | AirGradient | CC BY 4.0 | 864 | 2026-10-06 | 2026-11-17 |
| Lodhran | Ali Tareen Farms | 6135294 | Hawanama | CC BY 4.0 | 7273 | 2025-11-18 | 2026-12-21 |
| Loralai | Deputy Commissioner Office, Loralai | 6159775 | AirGradient | CC BY 4.0 | 5296 | 2025-12-10 | 2026-12-10 |
| Malir | Asif Gulistan-e-Johar | 4838712 | AirGradient | CC BY 4.0 | 10370 | 2025-06-23 | 2026-12-21 |
| Malir | Asif Gulistan-e-Johar | 6135505 | Hawanama | CC BY 4.0 | 2883 | 2025-11-20 | 2026-12-21 |
| Malir | Dawlance Pvt Ltd | 6135321 | Hawanama | CC BY 4.0 | 9026 | 2025-11-18 | 2026-12-21 |
| Malir | Engr Muzaffar Malir Cantonment, Askari 5 | 4840233 | AirGradient | CC BY 4.0 | 7922 | 2025-06-23 | 2026-12-21 |
| Malir | Engr Muzaffar Sir | 6135443 | Hawanama | CC BY 4.0 | 1284 | 2025-11-25 | 2026-12-21 |
| Malir | Faisal Cantonment A KHI | 6346774 | Hawanama | CC BY 4.0 | 5049 | 2026-05-13 | 2026-12-21 |
| Malir | Gulistan-e-Johar | 4808369 | AirGradient | CC BY 4.0 | 21 | 2025-06-20 | 2025-06-21 |
| Malir | Jamkanda | 6135354 | Hawanama | CC BY 4.0 | 7247 | 2025-11-18 | 2026-12-21 |
| Malir | NED Main Campus | 4837117 | AirGradient | CC BY 4.0 | 8074 | 2025-06-23 | 2026-12-21 |
| Malir | Welkin Hitech Instruments Pvt. Ltd. | 6416741 | AirGradient | CC BY 4.0 | 10 | 2026-06-24 | 2026-08-02 |
| Mandi Bahauddin | Sufi City | 6135296 | Hawanama | CC BY 4.0 | 7360 | 2025-11-18 | 2026-11-17 |
| Mansehra | Abbotabad Mansehra Road | 6135378 | Hawanama | CC BY 4.0 | 2815 | 2025-11-18 | 2026-03-27 |
| Mansehra | Hazara University, Mansehra | 6552026 | AirGradient | CC BY 4.0 | 918 | 2026-11-12 | 2026-12-21 |
| Mansehra | Mansehra Dhodial A | 6135288 | Hawanama | CC BY 4.0 | 6049 | 2025-11-18 | 2026-12-21 |
| Mingora | Malam Jabba Chairlift | 6135286 | Hawanama | CC BY 4.0 | 6542 | 2025-11-18 | 2026-11-18 |
| Mirpur Khas | St.Michael's Church, Tando Adam Road | 6135376 | Hawanama | CC BY 4.0 | 7330 | 2025-11-18 | 2026-12-05 |
| Mithi | Interloop pvt ltd  , Ajwa City  | 6551398 | AirGradient | CC BY 4.0 | 1029 | 2026-10-05 | 2026-11-19 |
| Mithi | Thar Press Club Mithi | 5000524 | AirGradient | CC BY 4.0 | 1148 | 2025-07-08 | 2026-10-13 |
| Mithi | Thar Press Club Mithi | 6551525 | AirGradient | CC BY 4.0 | 1002 | 2026-10-13 | 2026-11-25 |
| Multan | Cantt Public School & College | 4771378 | AirGradient | CC BY 4.0 | 9829 | 2025-06-17 | 2026-12-05 |
| Multan | District officer Industries / Registrar of Firms | 4779254 | AirGradient | CC BY 4.0 | 3274 | 2025-06-18 | 2026-12-05 |
| Multan | Khanewal Road near Shamsabad Colony | 6135365 | Hawanama | CC BY 4.0 | 7366 | 2025-11-18 | 2026-10-14 |
| Multan | Metropolitan corporation office  | 4760841 | AirGradient | CC BY 4.0 | 8368 | 2025-06-16 | 2026-12-05 |
| Multan | Muhammad Nawaz Sharif University of  Agriculture | 4770827 | AirGradient | CC BY 4.0 | 9867 | 2025-06-17 | 2026-12-05 |
| Multan | Muhammad Nawaz Sharif University of  Agriculture | 6135477 | Hawanama | CC BY 4.0 | 1480 | 2025-11-19 | 2026-12-05 |
| Multan | Multan Cantonment | 6135363 | Hawanama | CC BY 4.0 | 8778 | 2025-11-18 | 2026-12-21 |
| Multan | Multan Industrial Estate | 4758328 | AirGradient | CC BY 4.0 | 9908 | 2025-09-22 | 2026-12-05 |
| Multan | Multan Industrial Estate A | 6318844 | Hawanama | CC BY 4.0 | 5307 | 2026-04-23 | 2026-12-21 |
| Multan | Multan Industrial EState, Board of Management | 4757794 | AirGradient | CC BY 4.0 | 1 | 2025-06-16 | 2025-06-16 |
| Multan | Multan Northern Bypass B | 6318822 | Hawanama | CC BY 4.0 | 3848 | 2026-04-23 | 2026-12-19 |
| Multan | NFC IET Multan | 4767239 | AirGradient | CC BY 4.0 | 6881 | 2025-09-19 | 2026-12-03 |
| Multan | UC office, khushal colony | 4780772 | AirGradient | CC BY 4.0 | 927 | 2025-06-18 | 2026-01-30 |
| Multan | UC office, khushal colony | 6135445 | Hawanama | CC BY 4.0 | 35 | 2025-11-22 | 2025-11-26 |
| Multan | Walled cities Authority office | 6135522 | Hawanama | CC BY 4.0 | 284 | 2025-12-04 | 2026-09-22 |
| Multan | Walled cities Authority office  | 4755317 | AirGradient | CC BY 4.0 | 2183 | 2025-06-16 | 2026-09-22 |
| Multan | WASA office, Chungi #09 | 4756281 | AirGradient | CC BY 4.0 | 2 | 2025-06-16 | 2025-06-16 |
| Multan | WASA office, Chungi #09 | 4779736 | AirGradient | CC BY 4.0 | 5077 | 2025-06-18 | 2026-12-05 |
| Multan | women university | 4769229 | AirGradient | CC BY 4.0 | 10608 | 2025-06-17 | 2026-12-05 |
| Multan | WWF-Pakistan Multan Office | 6135367 | Hawanama | CC BY 4.0 | 785 | 2025-11-18 | 2026-10-02 |
| Murree | DC Office Murree | 4618315 | AirGradient | CC BY 4.0 | 3124 | 2025-06-04 | 2025-11-20 |
| Murree | Deputy Commissioner Office, Murree | 6137242 | AirGradient | CC BY 4.0 | 6113 | 2025-11-20 | 2026-12-05 |
| Murree | Govt Boys High School Rawat Murree | 6130291 | AirGradient | CC BY 4.0 | 7253 | 2025-11-14 | 2026-12-05 |
| Murree | Govt Girls High School Samli Tajjal Murree | 6130996 | AirGradient | CC BY 4.0 | 6328 | 2025-11-15 | 2026-12-05 |
| Murree | Govt Girls High School, Murree City | 6130288 | AirGradient | CC BY 4.0 | 8277 | 2025-11-14 | 2026-12-05 |
| Murree | Govt Sufi Abdul Aziz High School Kotli Sattian | 6131254 | AirGradient | CC BY 4.0 | 5229 | 2025-11-15 | 2026-10-21 |
| Muzaffarabad | DG Health adjacent Govt Girls High School Narrul, Muzaffarbad | 6149617 | AirGradient | CC BY 4.0 | 2190 | 2025-12-05 | 2026-11-18 |
| Muzaffarabad | Muzaffarabad Eid Gah Rd Makri A | 6318839 | Hawanama | CC BY 4.0 | 2125 | 2026-04-23 | 2026-11-13 |
| Muzaffargarh | Kot Adu PARCO B | 6318815 | Hawanama | CC BY 4.0 | 4481 | 2026-04-23 | 2026-12-21 |
| Nankana Sahib | Mahar Street Feroze Wattwan | 6135489 | Hawanama | CC BY 4.0 | 8188 | 2025-11-22 | 2026-12-21 |
| Nankana Sahib | Municipal Committee, Nankana Sahib | 6551527 | AirGradient | CC BY 4.0 | 655 | 2026-10-13 | 2026-11-19 |
| Narowal | Govt Boys High School, Narowal | 6138140 | AirGradient | CC BY 4.0 | 7725 | 2025-11-21 | 2026-11-25 |
| Nawabshah | Nawabshah | 6552129 | AirGradient | CC BY 4.0 | 172 | 2026-11-18 | 2026-11-25 |
| Okara | Okara Canal View B | 6318841 | Hawanama | CC BY 4.0 | 4409 | 2026-04-23 | 2026-12-21 |
| Okara | UNIVERSITY OF OKARA (CITY CAMPUS) | 6552083 | AirGradient | CC BY 4.0 | 26 | 2026-11-16 | 2026-11-17 |
| Okara | UNIVERSITY OF OKARA (MAIN CAMPUS) | 6552085 | AirGradient | CC BY 4.0 | 15 | 2026-11-16 | 2026-11-19 |
| Pakpattan | Lala Zar Colony, Mohallah Eid Gah | 6551450 | AirGradient | CC BY 4.0 | 400 | 2026-10-08 | 2026-11-19 |
| Pasrur | Ac Office Pasrur | 6135424 | Hawanama | CC BY 4.0 | 193 | 2025-12-18 | 2026-09-17 |
| Pasrur | Mc Office Pasrur | 4997881 | AirGradient | CC BY 4.0 | 3991 | 2025-09-19 | 2026-12-05 |
| Pattoki | MC Office Pattoki | 6551589 | AirGradient | CC BY 4.0 | 702 | 2026-10-19 | 2026-11-19 |
| Pattoki | NPPMCL-BALLOKI | 6135305 | Hawanama | CC BY 4.0 | 8476 | 2025-11-18 | 2026-12-03 |
| Peshawar | Abasyn University | 4600078 | AirGradient | CC BY 4.0 | 11740 | 2025-06-02 | 2026-12-21 |
| Peshawar | Ashrafia Colony | 4609354 | AirGradient | CC BY 4.0 | 5226 | 2025-06-03 | 2026-11-29 |
| Peshawar | Dalazak Road Peshawar | 6135372 | Hawanama | CC BY 4.0 | 566 | 2025-11-18 | 2026-03-27 |
| Peshawar | Directorate General Local Gov  | 4609262 | AirGradient | CC BY 4.0 | 4400 | 2025-06-03 | 2026-12-21 |
| Peshawar | EPA Office | 4614770 | AirGradient | CC BY 4.0 | 3928 | 2025-06-04 | 2026-10-02 |
| Peshawar | Gandhara University | 4952332 | AirGradient | CC BY 4.0 | 11450 | 2025-07-04 | 2026-11-28 |
| Peshawar | GT Road Peshawar | 6135331 | Hawanama | CC BY 4.0 | 2601 | 2025-11-18 | 2026-03-27 |
| Peshawar | Hayatabad phase 7 | 4605120 | AirGradient | CC BY 4.0 | 7973 | 2025-06-02 | 2026-12-21 |
| Peshawar | IMSciences Institute Peshwar | 4608419 | AirGradient | CC BY 4.0 | 11779 | 2025-06-03 | 2026-12-21 |
| Peshawar | IMSciences Peshwar | 6135499 | Hawanama | CC BY 4.0 | 4054 | 2025-11-20 | 2026-12-21 |
| Peshawar | Khyber Medical University  | 4609307 | AirGradient | CC BY 4.0 | 1973 | 2025-06-03 | 2026-12-10 |
| Peshawar | NIUIP | 4607068 | AirGradient | CC BY 4.0 | 11232 | 2025-06-03 | 2026-12-21 |
| Peshawar | Northwest Hospital Phase V Hayatabad Peshawar | 6135375 | Hawanama | CC BY 4.0 | 181 | 2025-11-18 | 2025-11-27 |
| Peshawar | Peshawar | 8088 | AirNow | US Public Domain | 38329 | 2019-06-16 | 2025-03-25 |
| Peshawar | Peshawar A Hayatabad | 6135342 | Hawanama | CC BY 4.0 | 6372 | 2025-11-18 | 2026-12-18 |
| Peshawar | Shaheed Benazir Women University | 4607067 | AirGradient | CC BY 4.0 | 8541 | 2025-06-03 | 2026-10-23 |
| Peshawar | Shaheed Benazir Women University | 6135432 | Hawanama | CC BY 4.0 | 2206 | 2025-12-03 | 2026-10-23 |
| Peshawar | Small industrial development board(SIDB) | 4605118 | AirGradient | CC BY 4.0 | 10504 | 2025-06-02 | 2026-12-21 |
| Peshawar | Small industrial development board(SIDB) | 6135506 | Hawanama | CC BY 4.0 | 3144 | 2025-11-20 | 2026-12-21 |
| Peshawar | Urban Policy Unit | 4645154 | AirGradient | CC BY 4.0 | 7774 | 2025-06-06 | 2026-12-21 |
| Peshawar | WWF Office | 6135431 | Hawanama | CC BY 4.0 | 4277 | 2025-11-20 | 2026-12-21 |
| Peshawar | WWF Office  | 4608423 | AirGradient | CC BY 4.0 | 12224 | 2025-06-03 | 2026-12-21 |
| Peshawar | WWF-Pakistan Peshawar Regional Office | 6135308 | Hawanama | CC BY 4.0 | 8932 | 2025-11-18 | 2026-12-21 |
| Pindi Bhattian | Bahuman-Pindi Bhattian | 6135290 | Hawanama | CC BY 4.0 | 722 | 2025-11-18 | 2026-06-16 |
| Pirmahal | Chak no. 326 gb Tehsil Pirmahal | 6551509 | AirGradient | CC BY 4.0 | 859 | 2026-10-12 | 2026-11-19 |
| Quetta | Bolan Medical Complex | 6135428 | Hawanama | CC BY 4.0 | 46 | 2025-11-19 | 2025-11-25 |
| Quetta | BUITEMS | 4758816 | AirGradient | CC BY 4.0 | 1249 | 2025-06-16 | 2025-08-20 |
| Quetta | BUITEMS | 5644395 | AirGradient | CC BY 4.0 | 6536 | 2025-09-02 | 2026-12-21 |
| Quetta | BUITEMS-Quetta-298638 | 288037 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 89 | 2023-10-03 | 2024-03-11 |
| Quetta | EPA OFFICE | 4771376 | AirGradient | CC BY 4.0 | 8550 | 2025-06-17 | 2026-12-14 |
| Quetta | EPA OFFICE | 6135438 | Hawanama | CC BY 4.0 | 3028 | 2025-11-22 | 2026-12-14 |
| Quetta | G3 Engineering Consultancy, Quetta | 4767718 | AirGradient | CC BY 4.0 | 8898 | 2025-06-17 | 2026-12-10 |
| Quetta | Helping hand Balochestan | 4770826 | AirGradient | CC BY 4.0 | 9812 | 2025-06-17 | 2026-11-10 |
| Quetta | Industries and Commerce | 4757303 | AirGradient | CC BY 4.0 | 6906 | 2025-06-16 | 2026-12-20 |
| Quetta | Industries and Commerce | 6135444 | Hawanama | CC BY 4.0 | 99 | 2025-11-19 | 2026-12-20 |
| Quetta | Institute of Public Health | 4767238 | AirGradient | CC BY 4.0 | 7990 | 2025-06-17 | 2026-11-26 |
| Quetta | Institute of Public Health | 6135509 | Hawanama | CC BY 4.0 | 2060 | 2025-11-19 | 2026-11-26 |
| Quetta | Irrigation Directorate | 5022173 | AirGradient | CC BY 4.0 | 3451 | 2025-07-10 | 2026-11-07 |
| Quetta | Jinnah Town Quetta  | 4771882 | AirGradient | CC BY 4.0 | 7960 | 2025-06-17 | 2026-12-21 |
| Quetta | Quetta Commissioner Office  | 4757304 | AirGradient | CC BY 4.0 | 5386 | 2025-06-16 | 2026-12-18 |
| Quetta | Sheikh Khalifa Bin Zayyad hospital | 6135495 | Hawanama | CC BY 4.0 | 229 | 2025-11-19 | 2026-12-21 |
| Quetta | Simongli Town, Quetta | 4769230 | AirGradient | CC BY 4.0 | 3663 | 2025-06-17 | 2026-12-21 |
| Quetta | SWISS Plaza Quetta | 4759316 | AirGradient | CC BY 4.0 | 7164 | 2025-06-16 | 2026-12-02 |
| Quetta | University of Balochistan | 4756280 | AirGradient | CC BY 4.0 | 11630 | 2025-06-16 | 2026-12-21 |
| Quetta | University of Balochistan | 6135462 | Hawanama | CC BY 4.0 | 3824 | 2025-11-20 | 2026-12-21 |
| Quetta | WWF-Pakistan Quetta Office | 6135334 | Hawanama | CC BY 4.0 | 1311 | 2025-11-18 | 2026-02-10 |
| Rahim Yar Khan | Government Boys Colony School, Rahim Yar Khan | 6137022 | AirGradient | CC BY 4.0 | 6346 | 2025-11-20 | 2026-12-05 |
| Rahim Yar Khan | Rahim Yar Khan Canal Rd B | 6318832 | Hawanama | CC BY 4.0 | 2008 | 2026-04-23 | 2026-12-21 |
| Rahim Yar Khan | WWF-Pakistan Rahim Yar Khan Office | 6135291 | Hawanama | CC BY 4.0 | 8784 | 2025-11-18 | 2026-12-21 |
| Raiwind | Bahria Town  | 6236626 | AirGradient | CC BY 4.0 | 5027 | 2026-02-11 | 2026-12-05 |
| Raiwind | Bahria Town B LHE | 6346783 | Hawanama | CC BY 4.0 | 4413 | 2026-05-13 | 2026-12-21 |
| Raiwind | Near Ada Plot, Raiwind Road | 6135374 | Hawanama | CC BY 4.0 | 8767 | 2025-11-18 | 2026-12-21 |
| Raiwind | Pajian, Raiwind | 4609261 | AirGradient | CC BY 4.0 | 5549 | 2025-06-03 | 2026-11-24 |
| Raiwind | Powerzone head office | 6135343 | Hawanama | CC BY 4.0 | 2965 | 2025-11-18 | 2026-04-28 |
| Rawalakot | Rawalakot A | 6318848 | Hawanama | CC BY 4.0 | 1003 | 2026-04-23 | 2026-06-06 |
| Rawalpindi | Bahria Town Phase 2 | 6135310 | Hawanama | CC BY 4.0 | 8986 | 2025-11-18 | 2026-12-21 |
| Rawalpindi | Conservator of Forest, North zone | 4567364 | AirGradient | CC BY 4.0 | 10143 | 2025-05-30 | 2026-12-05 |
| Rawalpindi | Dr Abuzar - Bahria Town, Phase 5 | 6135307 | Hawanama | CC BY 4.0 | 9048 | 2025-11-18 | 2026-12-21 |
| Rawalpindi | NASTP | 4917341 | AirGradient | CC BY 4.0 | 9829 | 2025-07-03 | 2026-12-05 |
| Rawalpindi | NASTP | 6135470 | Hawanama | CC BY 4.0 | 3245 | 2025-11-25 | 2026-12-05 |
| Rawalpindi | PHA Head Office | 4567932 | AirGradient | CC BY 4.0 | 9973 | 2025-05-30 | 2026-12-05 |
| Rawalpindi | PHA Head Office | 6135474 | Hawanama | CC BY 4.0 | 3024 | 2025-11-20 | 2026-12-05 |
| Rawalpindi | Rawalpindi A GT Road | 6135359 | Hawanama | CC BY 4.0 | 7299 | 2025-11-18 | 2026-12-21 |
| Rawalpindi | Rawalpindi Women University | 4554236 | AirGradient | CC BY 4.0 | 13036 | 2025-05-29 | 2026-12-05 |
| Rawalpindi | WASA Head Office 1 | 4565932 | AirGradient | CC BY 4.0 | 11297 | 2025-05-30 | 2026-12-05 |
| Rawalpindi | Westridge-1, Rawalpindi-402677 | 392074 | Not listed on OpenAQ Explorer | Not listed on OpenAQ Explorer | 91 | 2023-10-03 | 2024-03-11 |
| Rawalpindi | Westridge1 | 6135352 | Hawanama | CC BY 4.0 | 2973 | 2025-11-18 | 2026-04-16 |
| Rojhan | JDW Unit 1 | 6135339 | Hawanama | CC BY 4.0 | 7339 | 2025-11-18 | 2026-12-21 |
| Sadiqabad | Mudrsa Jamia ul Toheed Chak 150 | 6551364 | AirGradient | CC BY 4.0 | 1090 | 2026-10-02 | 2026-11-19 |
| Sahiwal | Sahiwal Arra Tulla Rd B | 6318831 | Hawanama | CC BY 4.0 | 1957 | 2026-04-23 | 2026-12-20 |
| Sahiwal | The Limit Group of Colleges | 6551528 | AirGradient | CC BY 4.0 | 800 | 2026-10-13 | 2026-11-19 |
| Sambrial | AC  Sambrial | 4725232 | AirGradient | CC BY 4.0 | 8260 | 2025-06-13 | 2026-12-05 |
| Sambrial | Union Council Sohwala | 4792975 | AirGradient | CC BY 4.0 | 5428 | 2025-09-19 | 2026-06-04 |
| Sargodha |  Qasim Park University Road  | 6551539 | AirGradient | CC BY 4.0 | 798 | 2026-10-14 | 2026-11-19 |
| Sargodha | Commissioner Office | 6551574 | AirGradient | CC BY 4.0 | 168 | 2026-10-17 | 2026-11-19 |
| Sargodha | Sargodha Defence View Society A | 6318825 | Hawanama | CC BY 4.0 | 4667 | 2026-04-23 | 2026-12-21 |
| Sargodha | TCS Sargodha Collage Campus | 6346771 | Hawanama | CC BY 4.0 | 54 | 2026-05-13 | 2026-05-15 |
| Sehwan | Jamshoro | 6552151 | AirGradient | CC BY 4.0 | 244 | 2026-11-20 | 2026-12-21 |
| Sheikhupura | Quaid e Azam Business Park | 6551943 | AirGradient | CC BY 4.0 | 314 | 2026-11-05 | 2026-11-19 |
| Shikarpur | Bhanbhra Muhalla (UC 6) | 6552050 | AirGradient | CC BY 4.0 | 750 | 2026-11-13 | 2026-12-21 |
| Sialkot | Agriculture  Office Emnabad Road | 4721112 | AirGradient | CC BY 4.0 | 3606 | 2025-06-13 | 2026-05-12 |
| Sialkot | Agriculture  Office Emnabad Road | 6135521 | Hawanama | CC BY 4.0 | 316 | 2025-11-26 | 2026-05-06 |
| Sialkot | Allama iqbal hospital | 4791416 | AirGradient | CC BY 4.0 | 4697 | 2025-06-19 | 2026-12-21 |
| Sialkot | Allama iqbal hospital | 6135513 | Hawanama | CC BY 4.0 | 517 | 2025-11-24 | 2026-12-21 |
| Sialkot | Craftive  Apparels, Defence Road | 4712608 | AirGradient | CC BY 4.0 | 274 | 2025-06-12 | 2025-06-27 |
| Sialkot | Dc Office Sialkot | 4630451 | AirGradient | CC BY 4.0 | 866 | 2025-06-05 | 2025-08-04 |
| Sialkot | Divisional Forest office Kotli Araian | 4722655 | AirGradient | CC BY 4.0 | 11055 | 2025-06-13 | 2026-12-21 |
| Sialkot | Divisional Forest office Kotli Araian | 6135469 | Hawanama | CC BY 4.0 | 2892 | 2025-11-20 | 2026-12-21 |
| Sialkot | Farhan Shah Labs | 3292849 | AirGradient | CC BY 4.0 | 16879 | 2024-11-30 | 2026-12-21 |
| Sialkot | Grand Asian University | 4792427 | AirGradient | CC BY 4.0 | 9186 | 2025-06-19 | 2026-11-02 |
| Sialkot | Hatim's AirVisual AQI Moniter - Chitti Sheikhan | 6135287 | Hawanama | CC BY 4.0 | 8463 | 2025-11-18 | 2026-12-18 |
| Sialkot | Muncipal Corporation, Sialkot | 6135423 | Hawanama | CC BY 4.0 | 22 | 2025-11-19 | 2025-11-25 |
| Sialkot | PHA, Sialkot | 4629400 | AirGradient | CC BY 4.0 | 6153 | 2025-06-05 | 2026-12-05 |
| Sialkot | PSGMEA | 4712030 | AirGradient | CC BY 4.0 | 7784 | 2025-06-12 | 2026-11-28 |
| Sialkot | Regional Ombudsman Office | 4710567 | AirGradient | CC BY 4.0 | 9976 | 2025-06-12 | 2026-12-05 |
| Sialkot | SCCI  | 4629401 | AirGradient | CC BY 4.0 | 8615 | 2025-06-05 | 2026-12-19 |
| Sialkot | Sialkot A | 6318835 | Hawanama | CC BY 4.0 | 3001 | 2026-04-23 | 2026-11-02 |
| Sialkot | Sialkot Aziz Garden B | 6346770 | Hawanama | CC BY 4.0 | 1658 | 2026-05-13 | 2026-12-21 |
| Sialkot | Sialkot Cantt | 4723667 | AirGradient | CC BY 4.0 | 3995 | 2025-06-13 | 2026-11-18 |
| Sialkot | Sialkot Cantt B | 6318840 | Hawanama | CC BY 4.0 | 1085 | 2026-04-23 | 2026-06-18 |
| Sialkot | Sialkot Medical College | 4803720 | AirGradient | CC BY 4.0 | 10548 | 2025-06-20 | 2026-12-02 |
| Sialkot | Social Walfare Sialkot | 5803519 | AirGradient | CC BY 4.0 | 7695 | 2025-09-16 | 2026-12-21 |
| Sialkot | Social Walfare Sialkot | 6135460 | Hawanama | CC BY 4.0 | 2453 | 2025-11-19 | 2026-12-21 |
| Sialkot | SWMC | 4721113 | AirGradient | CC BY 4.0 | 6745 | 2025-06-13 | 2026-12-05 |
| Sialkot | Ugoki Union Council | 5884439 | AirGradient | CC BY 4.0 | 3004 | 2025-09-23 | 2026-10-30 |
| Sialkot | Ugoki Union Council | 6135455 | Hawanama | CC BY 4.0 | 705 | 2025-12-04 | 2026-10-30 |
| Sialkot | University Of Sialkot | 4803208 | AirGradient | CC BY 4.0 | 7505 | 2025-06-20 | 2026-09-19 |
| Sialkot | University Of Sialkot | 6135446 | Hawanama | CC BY 4.0 | 1491 | 2025-12-04 | 2026-09-19 |
| Sialkot | WWF | 4708999 | AirGradient | CC BY 4.0 | 5021 | 2025-06-12 | 2026-09-22 |
| Sialkot | WWF | 6135523 | Hawanama | CC BY 4.0 | 263 | 2025-11-20 | 2026-09-22 |
| Sialkot | WWF-Pakistan Sialkot | 6135315 | Hawanama | CC BY 4.0 | 1686 | 2025-11-18 | 2026-03-16 |
| Skardu | Aga hadi chowk, near uswa boys school skardu | 6138366 | AirGradient | CC BY 4.0 | 2126 | 2025-11-21 | 2026-12-21 |
| Skardu | Main Bazar Skardu | 6135498 | Hawanama | CC BY 4.0 | 662 | 2025-11-19 | 2026-04-29 |
| Sukkur | WWF, Sukkur | 6138137 | AirGradient | CC BY 4.0 | 5529 | 2025-11-21 | 2026-12-21 |
| Sukkur | WWF-Pakistan Sukkur Office | 6135369 | Hawanama | CC BY 4.0 | 3908 | 2025-11-18 | 2026-05-16 |
| Taxila | DCL Hattar | 6135284 | Hawanama | CC BY 4.0 | 3324 | 2025-11-18 | 2026-07-12 |
| Taxila | Device 1, Suraj Gali | 6135441 | Hawanama | CC BY 4.0 | 8 | 2025-11-20 | 2025-11-20 |
| Taxila | Dewan Cement Hattar | 6135317 | Hawanama | CC BY 4.0 | 1688 | 2025-11-18 | 2026-02-05 |
| Taxila | Dewan Cement Hattar 2 | 6135300 | Hawanama | CC BY 4.0 | 1541 | 2025-11-18 | 2026-02-05 |
| Taxila | Dewan Cement Hattar 3 | 6135341 | Hawanama | CC BY 4.0 | 1567 | 2025-11-18 | 2026-02-05 |
| Taxila | Dewan Cement Hattar 4 | 6135362 | Hawanama | CC BY 4.0 | 1814 | 2025-11-18 | 2026-02-05 |
| Taxila | Dewan Cement Hattar 5 | 6135358 | Hawanama | CC BY 4.0 | 1585 | 2025-11-18 | 2026-02-05 |
| Vehari | Municipal Committee | 6551897 | AirGradient | CC BY 4.0 | 380 | 2026-11-03 | 2026-11-19 |
| Vehari | Vehari B | 6346772 | Hawanama | CC BY 4.0 | 1206 | 2026-05-13 | 2026-11-24 |
| Zafarwal | Govt Boys High School, Zafarwal | 6138207 | AirGradient | CC BY 4.0 | 5756 | 2025-11-21 | 2026-12-05 |

