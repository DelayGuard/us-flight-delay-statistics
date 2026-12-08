# Changelog

## 1.1.0 (prepared 7 December 2026; not yet published)
New
- `time_of_day/`: delay rate by scheduled departure band and hour, all origin airports and the 39 airports (with and without the 100-flight floor); morning vs evening by airport. Backs the 11.0% before 8 AM and 28.7% after 8 PM figures on delayguard.ai.
- `shutdown_2025/`: 39-airport tables for 1 Oct to 12 Nov 2025 vs 2024 and the FAA reduction window, window totals (39 airports and all origins), all-US monthly totals Sep-Dec 2024 and 2025.
- `tables/airport_delay_and_cancellation_rates_39_airports.csv`: cancellation rate for all 39 airports (the data-site file leaves 17 blank).
- `tables/thanksgiving_week_by_day_all_airports.csv`, `tables/thanksgiving_week_by_year_all_airports.csv`.
- `tables/winter_cancellations_by_airport_and_season.csv`.
- CITATION.cff, DATA-DICTIONARY.md, RECONCILIATION/, scripts/build_release.py and scripts/check_independent.py.
Changed
- `tables/thanksgiving_week_by_day.csv`, `_by_year.csv`, `_by_airport.csv`: new last column `airports_basis` (values unchanged).
- `tables/winter_cancellations_by_month.csv`: now winters 2022-23 to 2025-26 (12 months, was 9 calendar months), new columns `winter_season` and `airports_basis`.
- README and the other documentation: DOI line, bases, definitions, 100-flight floor documented.
Withdrawn
- `tables/winter_cancellations_by_airport.csv` (v1). It pooled the months Dec, Jan and Feb of calendar years 2024 and 2025 (Jan-Feb 2024, Dec 2024, Jan-Feb 2025, Dec 2025), which is not a winter season and gave different rates from delayguard.ai (for example DCA 4.34%). Use `winter_cancellations_by_airport_and_season.csv`.
Unchanged
- `data-site/` (3 files): byte-identical to the files on delayguard.ai/data. Documented, not altered: the 100-flight floor on hour rows, and the 17 blank cancellation cells.

## 1.0.0 (22 November 2026)
Eight tables, 2023-2025, published on GitHub, Kaggle, Hugging Face and Zenodo (DOI 10.5281/zenodo.24445333).
