# Reconciliation log: Time of day (new tables)

Release 1.1.0. Run Mon 07 Dec 2026 19:51 CET (Europe/Amsterdam). **Result: PASS**

## Method
1. **Maker**: `scripts/build_release.py` (DuckDB) reads the BTS monthly files (box parquet 2023-01 to 2026-02; December 2022 from the fresh zip) and writes the CSVs. Rates are computed from integer counts with exact decimals, rounded half-even to 2 decimals.
2. **Independent check**: `scripts/check_independent.py` (pandas only, no shared code or SQL with the maker). It reads **fresh BTS PREZIP zip files downloaded from transtats.bts.gov on 7 Dec 2026** (39 files, Dec 2022 to Feb 2026), re-implements the definitions from DATA-DICTIONARY.md, recomputes every row and every cell of every CSV below, and compares: counts must be exactly equal; rates must be within 0.005 points of the exact value 100*k/n.
3. **Page reconciliation**: `scripts/page_recon.py` fetches the live delayguard.ai pages and CSV downloads and compares them with the release tables (below).
4. **Sources**: row counts of the 38 fresh monthly files match the box parquet files month by month (0 differences; total 22,544,714 rows for 2022-12 to 2026-02). zip sha256 and row counts are in `RECONCILIATION/bts-source-files.md`.

Limit of this check: the maker and the checker were written by the same assistant (DG Press Cracker), with different code and a different data copy. Before upload, Chief (or another agent) should re-run `check_independent.py` and sign off.

## Independent recompute: 111 rows, 870 cells, **0 mismatches**

| file | rows | cells compared | mismatches |
|---|---:|---:|---:|
| delay_rate_by_departure_band_all_airports.csv | 12 | 36 | 0 |
| delay_rate_by_departure_hour_all_airports.csv | 24 | 72 | 0 |
| delay_rate_by_departure_hour_39_airports.csv | 24 | 144 | 0 |
| delay_rate_by_departure_band_39_airports.csv | 12 | 72 | 0 |
| morning_vs_evening_by_airport.csv | 39 | 546 | 0 |

## Live page reconciliation: 35 items, **0 not matching**

| page | item | release | live | match |
|---|---|---|---|---|
| /blog/morning-vs-evening-flight-delays (table 1) | Before 6 AM | 9.8% | 9.8% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 6 AM to 8 AM | 11.2% | 11.2% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 8 AM to 10 AM | 14.7% | 14.7% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 10 AM to noon | 17.4% | 17.4% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | Noon to 2 PM | 20.7% | 20.7% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 2 PM to 4 PM | 24.9% | 24.9% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 4 PM to 6 PM | 28.3% | 28.3% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | 6 PM to 8 PM | 30.1% | 30.1% | yes  |
| /blog/morning-vs-evening-flight-delays (table 1) | After 8 PM | 28.7% | 28.7% | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | EWR before 10 AM | 14.2 | 14.2 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | EWR after 4 PM | 32.5 | 32.5 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | EWR gap | 18.3 | 18.3 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | ORD before 10 AM | 16.5 | 16.5 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | ORD after 4 PM | 31.7 | 31.7 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | ORD gap | 15.2 | 15.2 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | LGA before 10 AM | 11.5 | 11.5 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | LGA after 4 PM | 28.6 | 28.6 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | LGA gap | 17.1 | 17.1 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | JFK before 10 AM | 15.3 | 15.3 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | JFK after 4 PM | 30.2 | 30.2 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | JFK gap | 14.9 | 14.9 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | MIA before 10 AM | 12.4 | 12.4 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | MIA after 4 PM | 34.4 | 34.4 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | MIA gap | 22.0 | 22.0 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | PHX before 10 AM | 10.9 | 10.9 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | PHX after 4 PM | 25.0 | 25.0 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | PHX gap | 14.2 | 14.2 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | SEA before 10 AM | 15.3 | 15.3 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | SEA after 4 PM | 23.9 | 23.9 | yes  |
| /blog/morning-vs-evening-flight-delays (table 2) | SEA gap | 8.6 | 8.6 | yes  |
| /blog/morning-vs-evening-flight-delays (text) | headline 11.0% | 11.0% | 11.0% | yes  |
| /blog/morning-vs-evening-flight-delays (text) | headline 28.7% | 28.7% | 28.7% | yes  |
| /blog/morning-vs-evening-flight-delays (text) | headline 21.2% | 21.2% | 21.2% | yes  |
| /blog/morning-vs-evening-flight-delays (text) | 5 to 6 AM hour 8.9% | 8.9% | 8.9% | yes  |
| /will-my-flight-be-delayed (text) | 11.0% before 8 AM and 28.7% after 8 PM | 11.0% / 28.7% | found | yes  |

## Differences found and how they are handled (not failures of this release)

- The 11.0% before 8 AM and 28.7% after 8 PM on delayguard.ai are the ALL-AIRPORTS pair (10.95% and 28.73% from 3,533,200 and 2,284,313 flights). The 39-airport roll-up of the published time-patterns CSV gives 10.8% / 29.0% after the 100-flight floor (and 10.9% / 29.0% with every cell). Both are correct for their basis; the release now publishes both with the basis in every row.
- The blog's airport table (7 airports) uses the 100-flight floor per airport-hour (for example MIA before 10 AM is 12.4% after the floor, 12.5% with every cell). The release publishes both versions; the floor version matches the blog cell for cell.
- The blog's gap column is the exact difference rounded to 1 decimal; the release gap is the difference of the 2-decimal rates (e.g. PHX 14.16, shown 14.2). Same value at 1 decimal.

## Sign-off

- Maker: DG Press Cracker, Mon 07 Dec 2026 19:51 CET (Europe/Amsterdam).
- Independent check script run: DG Press Cracker (second script, fresh data), Mon 07 Dec 2026 19:51 CET (Europe/Amsterdam): PASS.
- Human/agent second sign-off (Chief): PENDING.
- Matt word-for-word OK for upload: PENDING.
