# Niigata Holiday Lifeline (Shibata default)

**[Open the web app](https://kumi0708.github.io/shibata-holiday-lifeline/)** | [日本語](README.md)

An unofficial, responsive civic dashboard for Shibata City during the 2026–2027 New Year holiday. It displays verified published schedules, not live facility or operational status.

![Data and date processing](docs/images/pipeline.svg)

## Prefecture-wide expansion

![Municipal coverage and collections](docs/images/prefecture-coverage.svg)

Select any of Niigata Prefecture’s 30 municipalities. Shibata remains the default; direct links such as `?city=niigata` are supported. There are 289 published facility schedule entries across all 30 municipalities, 11,760 collection events across 209 groups in five municipalities (Shibata, Niigata City, Nagaoka, Awashimaura, Sekikawa), and published holiday clinic schedules in 12 municipalities. Official waste guidance and prefectural medical consultation are available across all 30. Unverified schedules are never inferred.

The municipal manifest, year-specific records, Niigata’s ward-based JSON subsets and shared prefectural service data keep records isolated. See the [Japanese README](README.md) for the data sources, converters and validation process.

## Prefecture-wide browser screenshots

![Niigata city displayed on desktop and mobile](docs/images/prefecture-browser-captures.svg)

All 122 browser assertions passed across 320, 390 and 1360 px, including all 30 municipality switches, district search, special collection and telephone links.

## Initial Shibata screenshots

![Actual desktop and mobile browser captures](docs/images/browser-captures.svg)

All 36 browser checks passed at 320, 390 and 1360 px. New Year's Day schedules and the next collection date were also checked.

## December 31 verification update

- Ikunesu's full closure includes newspaper and study areas; book return exceptions and alternative study space are now documented using the [facility notice](https://www.ikunesu-shibata.jp/adiary/adiary.cgi/01161).
- City hall closure and family-register submission instructions rechecked against the [city's official notice](https://www.city.shibata.lg.jp/machidukuri/about/chosha/1030286.html).
- Shibata emergency and dental clinics and nearby Nakajo clinic now display consultation hours separately from reception hours for Dec 29–Jan 3; verified closed dates are also explicit. [Prefectural clinic schedule](https://www.pref.niigata.lg.jp/uploaded/attachment/520015.pdf).
- Shibata's 21 waste collection groups and 829 scheduled events were already verified and included.

## Initial Shibata dataset

- 59 public-facility schedule entries with date navigation, status badges and search.
- 21 household-waste collection groups with 829 scheduled entries, waste-type filtering and a countdown.
- Published emergency clinic and telephone consultation schedules; official contact information.
- Seven transit notices or official links; two shrine destinations with map links and historical visitor counts.
- Japanese-first interface designed for desktop and mobile, with a year-separated JSON dataset.

## Sources and limitations

Checked on December 30 and 31, 2026 (JST); each source has its own date. See the [Japanese README](README.md#データの期間と出典) and the individual records for source URLs and coverage. Facility schedules cover Dec 28–Jan 5, waste Dec 1–Jan 31, clinic Dec 26–Jan 4. Unknown dates are not inferred. Check your local collection group, call before visiting a clinic, and dial 119 in an emergency. Historical visitor numbers are not a live crowd forecast. Official source material remains subject to its publisher's terms.

## Implementation

Plain HTML/CSS/JS, hosted on GitHub Pages. The browser resolves the current date in Asia/Tokyo, calculates differences from ISO calendar dates, and matches explicit published schedule entries. It never fills unknown holiday schedules with weekly assumptions. JSON files are served statically; no API key, user location or personal data collection is required.

```sh
python -m http.server 8000
python tools/test-waste.py
node --check app.js
# Requires curl and pdftotext:
python tools/convert-waste.py /tmp/shibata-waste-cache
```

For the next season, obtain new official schedules, update the converter and add a separate year-pair under `data/`. Validate the data before changing the season and date constants in app.js and the edition label in index.html. Do not reuse last year's unverified dates.

Run `python tools/test-prefecture.py` to validate all 30 municipalities and the five collection datasets.
