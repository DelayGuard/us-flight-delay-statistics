# US flight delay and cancellation statistics, 2023-2025 (DelayGuard open data), version 1.1.0

Aggregated US domestic flight statistics from the US Bureau of Transportation Statistics (BTS) On-Time Reporting Carrier On-Time Performance data. These are the tables behind https://www.delayguard.ai/data, the data studies at https://www.delayguard.ai/research, and the time-of-day figures in https://www.delayguard.ai/blog/morning-vs-evening-flight-delays.

**DOI (all versions, always the latest):** [10.5281/zenodo.24445333](https://doi.org/10.5281/zenodo.24445333). Also on [GitHub](https://github.com/DelayGuard/us-flight-delay-statistics), [Kaggle](https://www.kaggle.com/datasets/delayguard/us-flight-delay-and-cancellation-stats-2023-2025) and [Hugging Face](https://huggingface.co/datasets/delayguard/us-flight-delay-statistics). Licence: CC BY 4.0.

## What is new in 1.1.0
- **Time of day:** delay rate by scheduled departure band and hour for all origin airports (the 11.0% before 8 AM and 28.7% after 8 PM figures), the 39-airport version, and morning vs evening by airport.
- **2025 government shutdown:** 1 Oct to 12 Nov 2025 vs 2024 by airport, the FAA reduction-order window, window totals, and all-US monthly totals.
- **Fixes to version 1:** every table now states its airport basis; the 100-flight floor is documented; all 39 airports have a cancellation rate; the winter table uses winter seasons (1 Dec to end of Feb); Thanksgiving tables exist for both bases. See CHANGELOG.md.

## Files
| file | what | rows |
|---|---|---:|
| **Time of day (new)** | | |
| `time_of_day/delay_rate_by_departure_band_all_airports.csv` | Delay rate by scheduled departure band, all origin airports, January 2023 to December 2025. | 12 |
| `time_of_day/delay_rate_by_departure_hour_all_airports.csv` | Delay rate by scheduled departure hour (0-23), all origin airports. | 24 |
| `time_of_day/delay_rate_by_departure_band_39_airports.csv` | Same bands for the 39 airports, with and without the 100-flight floor (10.8% before 8 AM and 29.0% after 8 PM after the floor). | 12 |
| `time_of_day/delay_rate_by_departure_hour_39_airports.csv` | Hours for the 39 airports, with and without the 100-flight floor. | 24 |
| `time_of_day/morning_vs_evening_by_airport.csv` | Delay rate for flights scheduled before 10 AM and after 4 PM at each of the 39 airports, all cells and after the 100-flight floor (the floor version is what the blog post shows), with the gap in points. | 39 |
| **2025 government shutdown (new)** | | |
| `shutdown_2025/shutdown_2025_by_airport.csv` | 39 airports: cancellation and delay rates 1 Oct to 12 Nov 2025 (appropriations lapse) versus the same dates in 2024 and versus 3-30 Sep 2025. | 39 |
| `shutdown_2025/shutdown_2025_faa_reduction_window_by_airport.csv` | 39 airports, 7-16 Nov 2025 (FAA flight-reduction order in force) versus 7-16 Nov 2024. | 39 |
| `shutdown_2025/shutdown_2025_windows_summary.csv` | The five windows summed for the 39 airports and for all origin airports in the BTS file. | 10 |
| `shutdown_2025/shutdown_2025_monthly_all_us_airports.csv` | Calendar months September to December 2024 and 2025, all origin airports in the BTS file. | 8 |
| **Airport, airline and holiday tables** | | |
| `data-site/delayguard-airline-delay-cancellation-rates.csv` | 10 airlines: flights, delay rate and cancellation rate (v1 file, identical to the file on delayguard.ai/data). | 10 |
| `data-site/delayguard-airport-delay-rates.csv` | 39 airports by origin: flights, delay rate and cancellation rate (v1 file, identical to delayguard.ai/data). | 39 |
| `data-site/delayguard-time-patterns.csv` | Delay rate by scheduled departure hour, weekday and month across the 39 airports (v1 file, identical to delayguard.ai/data). | 40 |
| `tables/airport_delay_and_cancellation_rates_39_airports.csv` | All 39 airports with delay rate (2023-2025) and cancellation rate (2024-2025), computed from BTS. (new) | 39 |
| `tables/thanksgiving_week_by_day.csv` | Per day, Monday before to Monday after Thanksgiving, 2023-2025, 39 airports. | 24 |
| `tables/thanksgiving_week_by_day_all_airports.csv` | Same table for all origin airports in the BTS file. (new) | 24 |
| `tables/thanksgiving_week_by_year.csv` | The Thanksgiving window summed per year, 39 airports. | 3 |
| `tables/thanksgiving_week_by_year_all_airports.csv` | Same table for all origin airports in the BTS file. (new) | 3 |
| `tables/thanksgiving_week_by_airport.csv` | The Thanksgiving window per airport, 3 years pooled, 39 airports. | 39 |
| `tables/winter_cancellations_by_month.csv` | December, January and February by calendar month for winters 2022-23 to 2025-26, 39 airports, with BTS cancellation-cause counts. | 12 |
| `tables/winter_cancellations_by_airport_and_season.csv` | Per airport and winter season (1 Dec to end of Feb) and pooled, with weather-coded cancellations. (new) | 234 |

Column descriptions: DATA-DICTIONARY.md. Row counts and sha256 for every file: MANIFEST.md. How each table was checked: RECONCILIATION/.

## Source and method
- Source: BTS On-Time Reporting Carrier On-Time Performance, monthly files (https://transtats.bts.gov; data portal https://www.transportation.gov/data). US domestic flights by reporting carriers, January 2023 to December 2025 (20,928,579 scheduled flights), plus December 2022 and January to February 2026 for the winter seasons.
- A flight is **late** if it arrived 15 or more minutes after schedule (BTS ArrDel15 = 1; the US DOT/BTS standard, not the FAA one). Delay rate = late flights / flights with an arrival status; cancelled flights and diverted flights without an arrival status are left out. Cancellation rate = cancelled / scheduled flights.
- Airports are counted by origin. Some tables use the 39 DelayGuard airports and some use all origin airports in the BTS file; each table says which (`airports_basis`).
- Everything is observed history. There are no model outputs, forecasts or accuracy figures. BTS can revise its data; rates describe groups of flights, not any single flight.

## How these tables were checked
Every table was built from the BTS files and then recomputed row by row by a second, independent script on freshly downloaded BTS files, and compared with the live delayguard.ai pages. Results are in RECONCILIATION/ (status for this release: time_of_day: PASS, shutdown_2025: PASS, v1_fixes: PASS).

## Rebuild
```
pip install duckdb pandas
BTS_PARQUET_DIR=bts_parquet BTS_DEC2022_ZIP=bts_2022_12.zip python3 scripts/build_release.py out/
python3 scripts/check_independent.py bts_zips/ . check.json     # independent re-computation (pandas)
```
`bts_parquet/` holds one `bts_YYYY_MM.parquet` per month (2023-01 to 2026-02); `bts_zips/` holds the BTS PREZIP zip files.

## Cite
> DelayGuard. US flight delay and cancellation statistics, 2023-2025 (from BTS On-Time Performance data). https://www.delayguard.ai/data. DOI: https://doi.org/10.5281/zenodo.24445333

Use the DOI above for "latest"; the version DOI on the Zenodo record cites exactly version 1.1.0. Machine-readable: CITATION.cff.

Data page: https://www.delayguard.ai/data | Research: https://www.delayguard.ai/research | Maintainer: Matt van Arnhem, Founder & Airline Pilot, DelayGuard.
