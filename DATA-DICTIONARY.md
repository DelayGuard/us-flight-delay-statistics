# Data dictionary (version 1.1.0)

All files are UTF-8 CSV with a header row and snake_case columns. Rates are percentages with 2 decimals (not fractions, no % sign).

## Definitions used in every table

- **Source.** US Bureau of Transportation Statistics (BTS), On-Time Reporting Carrier On-Time Performance (monthly files, https://transtats.bts.gov). US domestic flights by reporting carriers. 20,928,579 scheduled flights from January 2023 to December 2025; 20,588,134 of them have an arrival status.
- **Late / delayed.** A flight that arrived 15 or more minutes after its scheduled arrival (BTS ArrDel15 = 1), the US DOT/BTS standard. This is not the FAA definition.
- **Delay rate.** Late flights divided by flights with an arrival status (ArrDel15 recorded). Cancelled flights and diverted flights without an arrival status are left out of the denominator.
- **Cancellation rate.** Cancelled flights divided by scheduled flights (cancelled flights included in the denominator).
- **Rounding.** Rates are computed from the integer counts and rounded half-even to 2 decimals. Point differences (`*_change_points`, `gap_points`) are the difference of the rounded rates.
- **Airport basis.** Airports are counted by origin. **39 airports** = the 39 DelayGuard airports (22 with a delay guide and 17 with a statistics page); **all origin airports** = every origin in the BTS file. Each table says which in its `airports_basis` column or in its description below. The two bases give different numbers by design (for example 11.0% vs 10.8% late before 8 AM).
- **Windows.** Delay figures in the time-of-day, airport and data-site files cover January 2023 to December 2025. Cancellation figures in the data-site and airport files cover 2024 and 2025. Other windows are in the column names.
- **100-flight floor.** delayguard.ai drops airport-hour cells with fewer than 100 flights with an arrival status when it builds hour tables. This is why the published `data-site/delayguard-time-patterns.csv` has 26,906 flights at 12 AM, where the all-cells count is 27,088 (and 3,493 vs 3,544 at 1 AM, 451,165 vs 451,174 at 10 PM, 153,485 vs 153,890 at 11 PM). The files in `time_of_day/` give both versions.
- **Hour 23.** BTS writes a scheduled departure at midnight as 2400 for 2 flights. They are counted in hour 23 and in the After 8 PM band.
- **Winter.** 1 December to the last day of February. 2023-24 = December 2023 to February 2024. The pooled rows add the seasons named. Winter 2025-26 uses BTS data through February 2026.
- **Thanksgiving window.** Monday before to Monday after Thanksgiving Day (fourth Thursday of November): 23 Nov 2023, 28 Nov 2024, 27 Nov 2025.
- **Shutdown windows.** 1 Oct to 12 Nov 2025 (inclusive) versus 1 Oct to 12 Nov 2024; 3 to 30 Sep 2025 (the 28 days before the lapse); 7 to 16 Nov 2025 versus 7 to 16 Nov 2024 (the FAA flight-reduction order was in force from 7 November; it ended at 6:00 a.m. ET on 17 November 2025). BTS does not tag any flight as delayed or cancelled because of the shutdown: weather and every other cause are in these numbers too.
- **Blank cells.** `data-site/delayguard-airport-delay-rates.csv` has a blank cancellation rate for 17 airports (BWI MDW DAL SAN DCA AUS STL HOU CVG IAD SNA OAK BUR SAT SMF ONT SJC) because delayguard.ai does not show it for those airports. The complete values are in `tables/airport_delay_and_cancellation_rates_39_airports.csv`. No other table has blank cells.
- **What this is not.** Observed history. No forecasts, no model output, no accuracy figures. BTS can revise figures. Rates describe groups of flights, not any single flight.

## Files and columns

### `data-site/delayguard-airline-delay-cancellation-rates.csv`

10 airlines: flights, delay rate and cancellation rate (v1 file, identical to the file on delayguard.ai/data). Basis: all airports the airline flew from; delay window 2023-2025, cancellation window 2024-2025. (10 rows)

| column | type | description |
|---|---|---|
| `airline` | string | Airline (BTS reporting carrier). |
| `status` | string | active, or historical for carriers that no longer fly (Spirit, Hawaiian). |
| `flights_delay_window` | integer | Flights with an arrival status in January 2023 to December 2025. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `delay_window` | string | Period for the delay figures. |
| `cancel_window` | string | Period for the cancellation figures. |

### `data-site/delayguard-airport-delay-rates.csv`

39 airports by origin: flights, delay rate and cancellation rate (v1 file, identical to delayguard.ai/data). Cancellation rate is blank for 17 airports because delayguard.ai does not show it for those statistics-page airports; tables/airport_delay_and_cancellation_rates_39_airports.csv has all 39. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `flights_delay_window` | integer | Flights with an arrival status in January 2023 to December 2025. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `delay_window` | string | Period for the delay figures. |
| `cancel_window` | string | Period for the cancellation figures. |

### `data-site/delayguard-time-patterns.csv`

Delay rate by scheduled departure hour, weekday and month across the 39 airports (v1 file, identical to delayguard.ai/data). Hour rows apply the 100-flight floor per airport-hour; see time_of_day/delay_rate_by_departure_hour_39_airports.csv for the floor-free numbers. (40 rows)

| column | type | description |
|---|---|---|
| `dimension` | string | Which breakdown the row is: scheduled_hour, weekday or month. |
| `value` | string | The hour label, weekday name or month name for the row. |
| `flights` | integer | Flights with an arrival status in the cell (after the 100-flight floor for airport-hour cells, see DATA-DICTIONARY.md). |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `airports_included` | integer | Number of airports in the roll-up (39). |
| `delay_window` | string | Period for the delay figures. |

### `shutdown_2025/shutdown_2025_by_airport.csv`

NEW in 1.1.0. 39 airports: cancellation and delay rates 1 Oct to 12 Nov 2025 (appropriations lapse) versus the same dates in 2024 and versus 3-30 Sep 2025. Same table as delayguard.ai/research/government-shutdown-flight-delays-2025, with counts. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `in_faa_7_nov_2025_reduction_order` | string | yes if the airport was on the FAA's 7 November 2025 list of 40 high-impact airports (Appendix A of the FAA emergency order). |
| `rank_by_cancel_change` | integer | 1 = largest increase in cancellation rate versus the same dates in 2024 (competition rank: airports with the same rounded change share the lower rank, e.g. 16, 16, 16, 19). |
| `scheduled_1oct_12nov_2025` | integer | Scheduled flights, 1 October to 12 November 2025 (appropriations lapse). |
| `cancelled_1oct_12nov_2025` | integer | Cancelled flights, 1 October to 12 November 2025 (appropriations lapse). |
| `cancel_rate_pct_1oct_12nov_2025` | number | Cancellation rate in percent, 1 October to 12 November 2025 (appropriations lapse). |
| `flights_arrival_status_1oct_12nov_2025` | integer | Flights with an arrival status, 1 October to 12 November 2025 (appropriations lapse). |
| `late_1oct_12nov_2025` | integer | Flights that arrived 15+ minutes late, 1 October to 12 November 2025 (appropriations lapse). |
| `delay_rate_pct_1oct_12nov_2025` | number | Delay rate in percent, 1 October to 12 November 2025 (appropriations lapse). |
| `scheduled_1oct_12nov_2024` | integer | Scheduled flights, 1 October to 12 November 2024 (same dates a year earlier). |
| `cancelled_1oct_12nov_2024` | integer | Cancelled flights, 1 October to 12 November 2024 (same dates a year earlier). |
| `cancel_rate_pct_1oct_12nov_2024` | number | Cancellation rate in percent, 1 October to 12 November 2024 (same dates a year earlier). |
| `flights_arrival_status_1oct_12nov_2024` | integer | Flights with an arrival status, 1 October to 12 November 2024 (same dates a year earlier). |
| `late_1oct_12nov_2024` | integer | Flights that arrived 15+ minutes late, 1 October to 12 November 2024 (same dates a year earlier). |
| `delay_rate_pct_1oct_12nov_2024` | number | Delay rate in percent, 1 October to 12 November 2024 (same dates a year earlier). |
| `cancel_change_points` | number | Cancellation rate minus the same-dates 2024 rate, in percentage points (difference of the rounded rates). |
| `delay_change_points` | number | Delay rate minus the same-dates 2024 rate, in percentage points (difference of the rounded rates). |
| `scheduled_3_30sep_2025` | integer | Scheduled flights, 3 to 30 September 2025 (28 days before the lapse). |
| `cancelled_3_30sep_2025` | integer | Cancelled flights, 3 to 30 September 2025 (28 days before the lapse). |
| `cancel_rate_pct_3_30sep_2025` | number | Cancellation rate in percent, 3 to 30 September 2025 (28 days before the lapse). |
| `flights_arrival_status_3_30sep_2025` | integer | Flights with an arrival status, 3 to 30 September 2025 (28 days before the lapse). |
| `late_3_30sep_2025` | integer | Flights that arrived 15+ minutes late, 3 to 30 September 2025 (28 days before the lapse). |
| `delay_rate_pct_3_30sep_2025` | number | Delay rate in percent, 3 to 30 September 2025 (28 days before the lapse). |

### `shutdown_2025/shutdown_2025_faa_reduction_window_by_airport.csv`

NEW in 1.1.0. 39 airports, 7-16 Nov 2025 (FAA flight-reduction order in force) versus 7-16 Nov 2024. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `in_faa_7_nov_2025_reduction_order` | string | yes if the airport was on the FAA's 7 November 2025 list of 40 high-impact airports (Appendix A of the FAA emergency order). |
| `scheduled_7_16nov_2025` | integer | Scheduled flights, 7 to 16 November 2025 (FAA reduction order in force). |
| `cancelled_7_16nov_2025` | integer | Cancelled flights, 7 to 16 November 2025 (FAA reduction order in force). |
| `cancel_rate_pct_7_16nov_2025` | number | Cancellation rate in percent, 7 to 16 November 2025 (FAA reduction order in force). |
| `flights_arrival_status_7_16nov_2025` | integer | Flights with an arrival status, 7 to 16 November 2025 (FAA reduction order in force). |
| `late_7_16nov_2025` | integer | Flights that arrived 15+ minutes late, 7 to 16 November 2025 (FAA reduction order in force). |
| `delay_rate_pct_7_16nov_2025` | number | Delay rate in percent, 7 to 16 November 2025 (FAA reduction order in force). |
| `scheduled_7_16nov_2024` | integer | Scheduled flights, 7 to 16 November 2024 (same dates a year earlier). |
| `cancelled_7_16nov_2024` | integer | Cancelled flights, 7 to 16 November 2024 (same dates a year earlier). |
| `cancel_rate_pct_7_16nov_2024` | number | Cancellation rate in percent, 7 to 16 November 2024 (same dates a year earlier). |
| `flights_arrival_status_7_16nov_2024` | integer | Flights with an arrival status, 7 to 16 November 2024 (same dates a year earlier). |
| `late_7_16nov_2024` | integer | Flights that arrived 15+ minutes late, 7 to 16 November 2024 (same dates a year earlier). |
| `delay_rate_pct_7_16nov_2024` | number | Delay rate in percent, 7 to 16 November 2024 (same dates a year earlier). |
| `cancel_change_points` | number | Cancellation rate minus the same-dates 2024 rate, in percentage points (difference of the rounded rates). |
| `delay_change_points` | number | Delay rate minus the same-dates 2024 rate, in percentage points (difference of the rounded rates). |

### `shutdown_2025/shutdown_2025_monthly_all_us_airports.csv`

NEW in 1.1.0. Calendar months September to December 2024 and 2025, all origin airports in the BTS file. (8 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `month` | integer | Calendar month number. |
| `month_name` | string | Calendar month name. |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `flights_arrived_15_plus_late` | integer | Flights that arrived 15 or more minutes late (ArrDel15 = 1). |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `shutdown_2025/shutdown_2025_windows_summary.csv`

NEW in 1.1.0. The five windows summed for the 39 airports and for all origin airports in the BTS file. (10 rows)

| column | type | description |
|---|---|---|
| `basis` | string | 39_airports or all_origins. |
| `window_id` | string | Window name: lapse, same_dates_2024, pre_shutdown, reduction, reduction_2024. |
| `from_date` | string | First day of the window (ISO date, inclusive). |
| `to_date` | string | Last day of the window (ISO date, inclusive). |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `flights_arrived_15_plus_late` | integer | Flights that arrived 15 or more minutes late (ArrDel15 = 1). |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/airport_delay_and_cancellation_rates_39_airports.csv`

NEW in 1.1.0. All 39 airports with delay rate (2023-2025) and cancellation rate (2024-2025), computed from BTS. Fills the 17 blank cancellation cells of the data-site airport file. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `scheduled_flights_2023_2025` | integer | Scheduled flights, January 2023 to December 2025. |
| `flights_with_arrival_status_2023_2025` | integer | Flights with an arrival status, January 2023 to December 2025. |
| `delay_rate_pct_2023_2025` | number | Delay rate in percent, January 2023 to December 2025. |
| `scheduled_flights_2024_2025` | integer | Scheduled flights, 2024 and 2025. |
| `cancelled_2024_2025` | integer | Cancelled flights, 2024 and 2025. |
| `cancel_rate_pct_2024_2025` | number | Cancellation rate in percent, 2024 and 2025 (the cancellation window used on delayguard.ai). |

### `tables/thanksgiving_week_by_airport.csv`

The Thanksgiving window per airport, 3 years pooled, 39 airports. 1.1.0 adds the airports_basis column. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/thanksgiving_week_by_day.csv`

Per day, Monday before to Monday after Thanksgiving, 2023-2025, 39 airports. 1.1.0 adds the airports_basis column. (24 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `flight_date` | string | Flight date (ISO). |
| `weekday` | string | Day of the week. |
| `days_from_thanksgiving` | integer | Days from Thanksgiving Day (0 = Thursday). |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/thanksgiving_week_by_day_all_airports.csv`

NEW in 1.1.0. Same table for all origin airports in the BTS file. (24 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `flight_date` | string | Flight date (ISO). |
| `weekday` | string | Day of the week. |
| `days_from_thanksgiving` | integer | Days from Thanksgiving Day (0 = Thursday). |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/thanksgiving_week_by_year.csv`

The Thanksgiving window summed per year, 39 airports. 1.1.0 adds the airports_basis column. (3 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `thanksgiving_date` | string | Thanksgiving Day (fourth Thursday of November). |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/thanksgiving_week_by_year_all_airports.csv`

NEW in 1.1.0. Same table for all origin airports in the BTS file. (3 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `thanksgiving_date` | string | Thanksgiving Day (fourth Thursday of November). |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/winter_cancellations_by_airport_and_season.csv`

NEW in 1.1.0. Per airport and winter season (1 Dec to end of Feb) and pooled, with weather-coded cancellations. Replaces the v1 winter_cancellations_by_airport.csv, which pooled calendar-year months and is withdrawn. (234 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `winter_season` | string | Winter = 1 December to the last day of February, e.g. 2023-24 = Dec 2023 to Feb 2024. pooled_* rows add the winters named. |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `weather_coded_cancelled_B` | integer | Cancellations coded B (weather) by BTS. |
| `weather_share_of_cancellations_pct` | number | B-coded cancellations divided by all cancellations, percent. |
| `weather_cancel_rate_pct` | number | B-coded cancellations divided by scheduled flights, percent. |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `tables/winter_cancellations_by_month.csv`

December, January and February by calendar month for winters 2022-23 to 2025-26, 39 airports, with BTS cancellation-cause counts. 1.1.0 adds the winter_season and airports_basis columns and the 2022-23 and 2025-26 winters. (12 rows)

| column | type | description |
|---|---|---|
| `year` | integer | Calendar year. |
| `month` | integer | Calendar month number. |
| `scheduled_flights` | integer | Flights scheduled (cancelled flights included). |
| `cancelled` | integer | Cancelled flights. |
| `cancel_rate_pct` | number | Cancelled flights divided by scheduled flights, in percent, 2 decimals. Blank = not published on delayguard.ai for that row (see DATA-DICTIONARY.md). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `cancelled_carrier_A` | integer | Cancellations coded A (carrier) by BTS. |
| `cancelled_weather_B` | integer | Cancellations coded B (weather) by BTS. |
| `cancelled_nas_C` | integer | Cancellations coded C (national air system) by BTS. |
| `cancelled_security_D` | integer | Cancellations coded D (security) by BTS. |
| `winter_season` | string | Winter = 1 December to the last day of February, e.g. 2023-24 = Dec 2023 to Feb 2024. pooled_* rows add the winters named. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `time_of_day/delay_rate_by_departure_band_39_airports.csv`

NEW in 1.1.0. Same bands for the 39 airports, with and without the 100-flight floor (10.8% before 8 AM and 29.0% after 8 PM after the floor). (12 rows)

| column | type | description |
|---|---|---|
| `departure_band` | string | Scheduled departure band (local time). |
| `scheduled_departure_from_local` | string | Band start, local scheduled departure time (HH:MM). |
| `scheduled_departure_to_local` | string | Band end, local scheduled departure time (HH:MM). |
| `flights_all_cells` | integer | Flights with an arrival status, every airport-hour cell included. |
| `late_all_cells` | integer | Late flights (15+ minutes), every airport-hour cell included. |
| `delay_rate_pct_all_cells` | number | Delay rate in percent, every airport-hour cell included. |
| `flights_after_100_flight_floor` | integer | Flights with an arrival status, leaving out airport-hour cells with fewer than 100 such flights (the rule used on delayguard.ai). |
| `late_after_100_flight_floor` | integer | Late flights (15+ minutes) after the 100-flight floor. |
| `delay_rate_pct_after_100_flight_floor` | number | Delay rate in percent after the 100-flight floor. These values equal the published data-site/delayguard-time-patterns.csv. |
| `window` | string | Period the row covers. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `time_of_day/delay_rate_by_departure_band_all_airports.csv`

NEW in 1.1.0. Delay rate by scheduled departure band, all origin airports, January 2023 to December 2025. The 11.0% before 8 AM and 28.7% after 8 PM figures on delayguard.ai come from this table. (12 rows)

| column | type | description |
|---|---|---|
| `departure_band` | string | Scheduled departure band (local time). |
| `scheduled_departure_from_local` | string | Band start, local scheduled departure time (HH:MM). |
| `scheduled_departure_to_local` | string | Band end, local scheduled departure time (HH:MM). |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `flights_arrived_15_plus_late` | integer | Flights that arrived 15 or more minutes late (ArrDel15 = 1). |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `window` | string | Period the row covers. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `time_of_day/delay_rate_by_departure_hour_39_airports.csv`

NEW in 1.1.0. Hours for the 39 airports, with and without the 100-flight floor. (24 rows)

| column | type | description |
|---|---|---|
| `scheduled_hour_local` | integer | Local scheduled departure hour, 0 to 23 (BTS CRSDepTime hundreds; 2400 is counted in hour 23). |
| `hour_label` | string | Hour as 12 AM ... 11 PM. |
| `flights_all_cells` | integer | Flights with an arrival status, every airport-hour cell included. |
| `late_all_cells` | integer | Late flights (15+ minutes), every airport-hour cell included. |
| `delay_rate_pct_all_cells` | number | Delay rate in percent, every airport-hour cell included. |
| `flights_after_100_flight_floor` | integer | Flights with an arrival status, leaving out airport-hour cells with fewer than 100 such flights (the rule used on delayguard.ai). |
| `late_after_100_flight_floor` | integer | Late flights (15+ minutes) after the 100-flight floor. |
| `delay_rate_pct_after_100_flight_floor` | number | Delay rate in percent after the 100-flight floor. These values equal the published data-site/delayguard-time-patterns.csv. |
| `window` | string | Period the row covers. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `time_of_day/delay_rate_by_departure_hour_all_airports.csv`

NEW in 1.1.0. Delay rate by scheduled departure hour (0-23), all origin airports. (24 rows)

| column | type | description |
|---|---|---|
| `scheduled_hour_local` | integer | Local scheduled departure hour, 0 to 23 (BTS CRSDepTime hundreds; 2400 is counted in hour 23). |
| `hour_label` | string | Hour as 12 AM ... 11 PM. |
| `flights_with_arrival_status` | integer | Flights with a BTS arrival status (ArrDel15 recorded). The denominator of the delay rate. |
| `flights_arrived_15_plus_late` | integer | Flights that arrived 15 or more minutes late (ArrDel15 = 1). |
| `delay_rate_pct` | number | Share of flights that arrived 15 or more minutes after schedule (BTS ArrDel15 = 1), in percent, 2 decimals. Cancelled flights and flights without an arrival status are excluded. |
| `window` | string | Period the row covers. |
| `airports_basis` | string | Which airports are in the row: the 39 DelayGuard airports (by origin) or all origin airports in the BTS file. |

### `time_of_day/morning_vs_evening_by_airport.csv`

NEW in 1.1.0. Delay rate for flights scheduled before 10 AM and after 4 PM at each of the 39 airports, all cells and after the 100-flight floor (the floor version is what the blog post shows), with the gap in points. (39 rows)

| column | type | description |
|---|---|---|
| `airport_code` | string | IATA code of the origin airport. |
| `airport` | string | Airport name. |
| `flights_before_10_am_all_cells` | integer | Flights with an arrival status scheduled to depart before 10:00 local, every airport-hour cell included. |
| `late_before_10_am_all_cells` | integer | Late flights (15+ minutes) among them. |
| `delay_rate_pct_before_10_am_all_cells` | number | Delay rate in percent. |
| `flights_before_10_am_after_floor` | integer | Same, leaving out airport-hour cells with fewer than 100 flights (the rule used on delayguard.ai airport tables). |
| `late_before_10_am_after_floor` | integer | Late flights among them. |
| `delay_rate_pct_before_10_am_after_floor` | number | Delay rate in percent. These are the values shown on the delayguard.ai blog post. |
| `flights_after_4_pm_all_cells` | integer | Flights with an arrival status scheduled to depart at 16:00 local or later, every airport-hour cell included. |
| `late_after_4_pm_all_cells` | integer | Late flights (15+ minutes) among them. |
| `delay_rate_pct_after_4_pm_all_cells` | number | Delay rate in percent. |
| `flights_after_4_pm_after_floor` | integer | Same, after the 100-flight floor. |
| `late_after_4_pm_after_floor` | integer | Late flights among them. |
| `delay_rate_pct_after_4_pm_after_floor` | number | Delay rate in percent. |
| `gap_points_all_cells` | number | After-4-PM rate minus before-10-AM rate, in percentage points (difference of the rounded rates), all cells. |
| `gap_points_after_floor` | number | Same after the 100-flight floor. |
| `window` | string | Period the row covers. |
