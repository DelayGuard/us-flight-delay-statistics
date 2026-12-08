#!/usr/bin/env python3
"""Build the v1.1.0 tables from BTS On-Time Reporting Carrier On-Time Performance monthly files.

Maker script (DuckDB). Counts come from SQL; every rate is computed here from the integer
counts with exact decimal arithmetic, rounded half-even to 2 decimals (same rule as the
delayguard.ai studies). Nothing is estimated.

Usage:
  BTS_PARQUET_DIR=/path/to/parquet  BTS_DEC2022_ZIP=/path/to/bts_2022_12.zip  python3 build_release.py OUT_DIR
Parquet files are named bts_YYYY_MM.parquet (2023-01 .. 2026-02 needed). The December 2022 month
(only needed for the 2022-23 winter) is read from its BTS PREZIP zip.
"""
import csv, datetime, glob, io, os, sys, tempfile, zipfile
from decimal import Decimal, ROUND_HALF_EVEN
import duckdb

OUT = sys.argv[1]
PQ = os.environ["BTS_PARQUET_DIR"]
DEC22 = os.environ.get("BTS_DEC2022_ZIP")
SITE_AIRPORT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data-site", "delayguard-airport-delay-rates.csv")

REDUCTION_AIRPORTS = set("""ANC ATL BOS BWI CLT CVG DAL DCA DEN DFW DTW EWR FLL HNL HOU IAD IAH IND JFK LAS
LAX LGA MCO MDW MEM MIA MSP OAK ONT ORD PDX PHL PHX SAN SDF SEA SFO SLC TEB TPA""".split())  # FAA emergency order, Appendix A (40 airports)
A39 = {r["airport_code"]: r["airport"] for r in csv.DictReader(open(SITE_AIRPORT_CSV))}
assert len(A39) == 39

def pct(k, n):
    if not n: return ""
    return str((Decimal(100) * Decimal(k) / Decimal(n)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))
def pp(a, b):  # difference of the rounded rates, in points
    if a == "" or b == "": return ""
    return str((Decimal(a) - Decimal(b)).quantize(Decimal("0.01")))
def w(name, head, rows):
    path = os.path.join(OUT, name); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n"); cw.writerow(head); cw.writerows(rows)
    print("wrote", name, len(rows))

con = duckdb.connect()
files = sorted(glob.glob(f"{PQ}/bts_20*_*.parquet"))
need = [f for f in files if "2023_01" <= os.path.basename(f)[4:11] <= "2026_02"]
sel = "cast(FlightDate as date) fd, Origin, cast(CRSDepTime as int) dep, cast(Cancelled as int) canc, cast(Diverted as int) div, ArrDel15 late, CancellationCode cc"
parts = [f"select {sel} from read_parquet('{f}')" for f in need]
if DEC22:
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(DEC22) as z:
        nm = [n for n in z.namelist() if n.endswith(".csv")][0]; z.extract(nm, tmp)
    parts.append(f"select cast(FlightDate as date) fd, Origin, cast(CRSDepTime as int) dep, cast(Cancelled as int) canc, cast(Diverted as int) div, ArrDel15 late, CancellationCode cc from read_csv('{tmp}/{nm}', header=true, all_varchar=false, sample_size=-1)")
con.execute("create table f as " + " union all ".join(parts))
print("rows", con.execute("select count(*) from f").fetchone())
ap_list = ",".join(f"'{a}'" for a in A39)
con.execute(f"create view f39 as select * from f where Origin in ({ap_list})")

CNT = "count(*) sched, coalesce(sum(canc),0) canc, count(late) arr, coalesce(sum(late),0) late"
WINDOW = "January 2023 to December 2025"
def band_sql(col):
    return f"""case when {col}<600 then 1 when {col}<800 then 2 when {col}<1000 then 3 when {col}<1200 then 4 when {col}<1400 then 5
        when {col}<1600 then 6 when {col}<1800 then 7 when {col}<2000 then 8 else 9 end"""
BANDS = {1: ("Before 6 AM", "00:00", "05:59"), 2: ("6 AM to 8 AM", "06:00", "07:59"), 3: ("8 AM to 10 AM", "08:00", "09:59"),
         4: ("10 AM to noon", "10:00", "11:59"), 5: ("Noon to 2 PM", "12:00", "13:59"), 6: ("2 PM to 4 PM", "14:00", "15:59"),
         7: ("4 PM to 6 PM", "16:00", "17:59"), 8: ("6 PM to 8 PM", "18:00", "19:59"), 9: ("After 8 PM", "20:00", "23:59")}
def hlabel(h): return f"{(h % 12) or 12} {'AM' if h < 12 else 'PM'}"
RANGE = "fd between date '2023-01-01' and date '2025-12-31'"
TOD_HEAD = ["flights_with_arrival_status", "flights_arrived_15_plus_late", "delay_rate_pct", "window", "airports_basis"]

# ---------------- time of day, all airports ----------------
ALL = "all origin airports in the BTS file"
rows = []
for b, n, late in con.execute(f"select {band_sql('dep')} b, count(late), sum(late) from f where {RANGE} group by 1 order by 1").fetchall():
    nm, s, e = BANDS[b]; rows.append([nm, s, e, n, int(late), pct(late, n), WINDOW, ALL])
tot = {k: con.execute(f"select count(late), sum(late) from f where {RANGE} and {c}").fetchone() for k, c in
       [("before_8_am", "dep<800"), ("after_8_pm", "dep>=2000"), ("all_flights", "true")]}
for k, nm, s, e in [("before_8_am", "Before 8 AM (summary)", "00:00", "07:59"), ("after_8_pm", "After 8 PM (summary)", "20:00", "23:59"), ("all_flights", "All flights (summary)", "00:00", "23:59")]:
    n, late = tot[k]; rows.append([nm, s, e, n, int(late), pct(late, n), WINDOW, ALL])
w("time_of_day/delay_rate_by_departure_band_all_airports.csv", ["departure_band", "scheduled_departure_from_local", "scheduled_departure_to_local"] + TOD_HEAD, rows)
rows = []
for h, n, late in con.execute(f"select least(dep//100,23) h, count(late), sum(late) from f where {RANGE} group by 1 order by 1").fetchall():
    rows.append([h, hlabel(h), n, int(late), pct(late, n), WINDOW, ALL])
w("time_of_day/delay_rate_by_departure_hour_all_airports.csv", ["scheduled_hour_local", "hour_label"] + TOD_HEAD, rows)

# ---------------- time of day, 39 airports (with and without the 100-flight cell floor) ----------------
B39 = "the 39 DelayGuard airports (by origin)"
cells = con.execute(f"select Origin, least(dep//100,23) h, count(late) n, sum(late) d from f39 where {RANGE} group by 1,2").fetchall()
def roll(filt, floor):
    n = d = 0
    for o, h, c, dd in cells:
        if filt(h) and (c >= 100 or not floor): n += c; d += int(dd or 0)
    return n, d
rows = []
for h in range(24):
    na, da = roll(lambda x: x == h, False); nf, df = roll(lambda x: x == h, True)
    rows.append([h, hlabel(h), na, da, pct(da, na), nf, df, pct(df, nf), WINDOW, B39])
w("time_of_day/delay_rate_by_departure_hour_39_airports.csv",
  ["scheduled_hour_local", "hour_label", "flights_all_cells", "late_all_cells", "delay_rate_pct_all_cells", "flights_after_100_flight_floor", "late_after_100_flight_floor", "delay_rate_pct_after_100_flight_floor", "window", "airports_basis"], rows)
def hr(b):
    s, e = {1: (0, 5), 2: (6, 7), 3: (8, 9), 4: (10, 11), 5: (12, 13), 6: (14, 15), 7: (16, 17), 8: (18, 19), 9: (20, 23)}[b]; return s, e
rows = []
specs = [(BANDS[b][0], BANDS[b][1], BANDS[b][2], hr(b)) for b in range(1, 10)] + [("Before 8 AM (summary)", "00:00", "07:59", (0, 7)), ("After 8 PM (summary)", "20:00", "23:59", (20, 23)), ("All flights (summary)", "00:00", "23:59", (0, 23))]
for nm, s, e, (h0, h1) in specs:
    na, da = roll(lambda x: h0 <= x <= h1, False); nf, df = roll(lambda x: h0 <= x <= h1, True)
    rows.append([nm, s, e, na, da, pct(da, na), nf, df, pct(df, nf), WINDOW, B39])
w("time_of_day/delay_rate_by_departure_band_39_airports.csv",
  ["departure_band", "scheduled_departure_from_local", "scheduled_departure_to_local", "flights_all_cells", "late_all_cells", "delay_rate_pct_all_cells", "flights_after_100_flight_floor", "late_after_100_flight_floor", "delay_rate_pct_after_100_flight_floor", "window", "airports_basis"], rows)
# morning vs evening by airport (all cells and after the 100-flight floor, per airport-hour cell)
rows = []
hc = con.execute(f"select Origin, least(dep//100,23) h, count(late) n, sum(late) d from f39 where {RANGE} group by 1,2").fetchall()
def side(o, h0, h1, floor):
    n = d = 0
    for oo, h, c, dd in hc:
        if oo == o and h0 <= h <= h1 and (c >= 100 or not floor): n += c; d += int(dd or 0)
    return n, d, pct(d, n)
for o in sorted(A39):
    m0, e0, m1, e1 = side(o, 0, 9, False), side(o, 16, 23, False), side(o, 0, 9, True), side(o, 16, 23, True)
    rows.append([o, A39[o], *m0, *m1, *e0, *e1, pp(e0[2], m0[2]), pp(e1[2], m1[2]), WINDOW])
w("time_of_day/morning_vs_evening_by_airport.csv",
  ["airport_code", "airport", "flights_before_10_am_all_cells", "late_before_10_am_all_cells", "delay_rate_pct_before_10_am_all_cells", "flights_before_10_am_after_floor", "late_before_10_am_after_floor", "delay_rate_pct_before_10_am_after_floor",
   "flights_after_4_pm_all_cells", "late_after_4_pm_all_cells", "delay_rate_pct_after_4_pm_all_cells", "flights_after_4_pm_after_floor", "late_after_4_pm_after_floor", "delay_rate_pct_after_4_pm_after_floor",
   "gap_points_all_cells", "gap_points_after_floor", "window"], rows)

# ---------------- shutdown 2025 ----------------
WIN = {"lapse": ("2025-10-01", "2025-11-12"), "same_dates_2024": ("2024-10-01", "2024-11-12"), "pre_shutdown": ("2025-09-03", "2025-09-30"),
       "reduction": ("2025-11-07", "2025-11-16"), "reduction_2024": ("2024-11-07", "2024-11-16")}
def wincounts(view, key, grp):
    a, b = WIN[key]
    return {r[0]: r[1:] for r in con.execute(f"select {grp} g, count(*) sched, sum(canc) c, count(late) arr, sum(late) late from {view} where fd between date '{a}' and date '{b}' group by 1").fetchall()}
def block(c):
    s, cc, arr, late = c; return s, int(cc), arr, int(late), pct(cc, s), pct(late, arr)
S = {k: wincounts("f39", k, "Origin") for k in WIN}
rows = []
for o in A39:
    L, P, Pre = block(S["lapse"][o]), block(S["same_dates_2024"][o]), block(S["pre_shutdown"][o])
    rows.append([o, A39[o], "yes" if o in REDUCTION_AIRPORTS else "no", L[0], L[1], L[4], L[2], L[3], L[5], P[0], P[1], P[4], P[2], P[3], P[5], pp(L[4], P[4]), pp(L[5], P[5]), Pre[0], Pre[1], Pre[4], Pre[2], Pre[3], Pre[5]])
rows.sort(key=lambda r: (-Decimal(r[15]), r[0]))
chg = [Decimal(r[15]) for r in rows]
for r in rows: r.insert(3, 1 + sum(1 for x in chg if x > Decimal(r[15])))   # competition rank (1, 2, 2, 4): ties share the lower rank, as on delayguard.ai
w("shutdown_2025/shutdown_2025_by_airport.csv",
  ["airport_code", "airport", "in_faa_7_nov_2025_reduction_order", "rank_by_cancel_change",
   "scheduled_1oct_12nov_2025", "cancelled_1oct_12nov_2025", "cancel_rate_pct_1oct_12nov_2025", "flights_arrival_status_1oct_12nov_2025", "late_1oct_12nov_2025", "delay_rate_pct_1oct_12nov_2025",
   "scheduled_1oct_12nov_2024", "cancelled_1oct_12nov_2024", "cancel_rate_pct_1oct_12nov_2024", "flights_arrival_status_1oct_12nov_2024", "late_1oct_12nov_2024", "delay_rate_pct_1oct_12nov_2024",
   "cancel_change_points", "delay_change_points",
   "scheduled_3_30sep_2025", "cancelled_3_30sep_2025", "cancel_rate_pct_3_30sep_2025", "flights_arrival_status_3_30sep_2025", "late_3_30sep_2025", "delay_rate_pct_3_30sep_2025"], rows)
rows = []
for o in A39:
    L, P = block(S["reduction"][o]), block(S["reduction_2024"][o])
    rows.append([o, A39[o], "yes" if o in REDUCTION_AIRPORTS else "no", L[0], L[1], L[4], L[2], L[3], L[5], P[0], P[1], P[4], P[2], P[3], P[5], pp(L[4], P[4]), pp(L[5], P[5])])
rows.sort(key=lambda r: (-Decimal(r[15]), r[0]))
w("shutdown_2025/shutdown_2025_faa_reduction_window_by_airport.csv",
  ["airport_code", "airport", "in_faa_7_nov_2025_reduction_order", "scheduled_7_16nov_2025", "cancelled_7_16nov_2025", "cancel_rate_pct_7_16nov_2025", "flights_arrival_status_7_16nov_2025", "late_7_16nov_2025", "delay_rate_pct_7_16nov_2025",
   "scheduled_7_16nov_2024", "cancelled_7_16nov_2024", "cancel_rate_pct_7_16nov_2024", "flights_arrival_status_7_16nov_2024", "late_7_16nov_2024", "delay_rate_pct_7_16nov_2024", "cancel_change_points", "delay_change_points"], rows)
rows = []
for basis, view, bn in [("39_airports", "f39", B39), ("all_origins", "f", ALL)]:
    for k, (a, b) in WIN.items():
        c = block(con.execute(f"select count(*), sum(canc), count(late), sum(late) from {view} where fd between date '{a}' and date '{b}'").fetchone())
        rows.append([basis, k, a, b, c[0], c[1], c[4], c[2], c[3], c[5], bn])
w("shutdown_2025/shutdown_2025_windows_summary.csv",
  ["basis", "window_id", "from_date", "to_date", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "flights_arrived_15_plus_late", "delay_rate_pct", "airports_basis"], rows)
rows = []
for y in (2024, 2025):
    for m in (9, 10, 11, 12):
        c = block(con.execute(f"select count(*), sum(canc), count(late), sum(late) from f where year(fd)={y} and month(fd)={m}").fetchone())
        rows.append([y, m, datetime.date(y, m, 1).strftime("%B"), c[0], c[1], c[4], c[2], c[3], c[5], ALL])
w("shutdown_2025/shutdown_2025_monthly_all_us_airports.csv",
  ["year", "month", "month_name", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "flights_arrived_15_plus_late", "delay_rate_pct", "airports_basis"], rows)

# ---------------- fixes: airport table, Thanksgiving, winter ----------------
rows = []
for o in A39:
    a = con.execute(f"select count(*), count(late), sum(late) from f where Origin='{o}' and {RANGE}").fetchone()
    c = con.execute(f"select count(*), sum(canc) from f where Origin='{o}' and year(fd) in (2024,2025)").fetchone()
    rows.append([o, A39[o], a[0], a[1], pct(a[2], a[1]), c[0], int(c[1]), pct(c[1], c[0])])
w("tables/airport_delay_and_cancellation_rates_39_airports.csv",
  ["airport_code", "airport", "scheduled_flights_2023_2025", "flights_with_arrival_status_2023_2025", "delay_rate_pct_2023_2025", "scheduled_flights_2024_2025", "cancelled_2024_2025", "cancel_rate_pct_2024_2025"],
  sorted(rows, key=lambda r: -Decimal(r[4])))
def thx(y):
    d = datetime.date(y, 11, 1); return d + datetime.timedelta((3 - d.weekday()) % 7 + 21)
T = {y: thx(y) for y in (2023, 2024, 2025)}
def twin(view):
    return " or ".join(f"fd between date '{d - datetime.timedelta(3)}' and date '{d + datetime.timedelta(4)}'" for d in T.values())
def rr(c): return [c[0], int(c[1]), pct(c[1], c[0]), c[2], pct(c[3], c[2])]
for suffix, view, bn in [("", "f39", "39 airports (origin)"), ("_all_airports", "f", "all origin airports in the BTS file")]:
    rows = []
    for y, d in T.items():
        for r in con.execute(f"select fd, count(*), sum(canc), count(late), sum(late) from {view} where fd between date '{d - datetime.timedelta(3)}' and date '{d + datetime.timedelta(4)}' group by 1 order by 1").fetchall():
            fd = r[0]; rows.append([y, fd.strftime("%Y-%m-%d"), fd.strftime("%A"), (fd - d).days] + rr((r[1], r[2], r[3], r[4])) + [bn])
    w(f"tables/thanksgiving_week_by_day{suffix}.csv", ["year", "flight_date", "weekday", "days_from_thanksgiving", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "delay_rate_pct", "airports_basis"], rows)
    rows = []
    for y, d in T.items():
        r = con.execute(f"select count(*), sum(canc), count(late), sum(late) from {view} where fd between date '{d - datetime.timedelta(3)}' and date '{d + datetime.timedelta(4)}'").fetchone()
        rows.append([y, d.isoformat()] + rr(r) + [bn])
    w(f"tables/thanksgiving_week_by_year{suffix}.csv", ["year", "thanksgiving_date", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "delay_rate_pct", "airports_basis"], rows)
rows = []
for o in A39:
    r = con.execute(f"select count(*), sum(canc), count(late), sum(late) from f where Origin='{o}' and ({twin('f')})").fetchone()
    rows.append([o] + rr(r) + ["39 airports (origin), 2023-2025 pooled"])
rows.sort(key=lambda r: -r[1])
w("tables/thanksgiving_week_by_airport.csv", ["airport_code", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "delay_rate_pct", "airports_basis"], rows)

WINTERS = {"2022-23": ((2022, 12), (2023, 1), (2023, 2)), "2023-24": ((2023, 12), (2024, 1), (2024, 2)), "2024-25": ((2024, 12), (2025, 1), (2025, 2)), "2025-26": ((2025, 12), (2026, 1), (2026, 2))}
rows = []
for ws, months in WINTERS.items():
    for (y, m) in months:
        r = con.execute(f"""select count(*), sum(canc), count(late), sum(late), sum((cc='A')::int), sum((cc='B')::int), sum((cc='C')::int), sum((cc='D')::int) from f39 where year(fd)={y} and month(fd)={m}""").fetchone()
        rows.append([y, m, r[0], int(r[1]), pct(r[1], r[0]), r[2], pct(r[3], r[2]), r[4], r[5], r[6], r[7], ws, "39 airports (origin)"])
w("tables/winter_cancellations_by_month.csv",
  ["year", "month", "scheduled_flights", "cancelled", "cancel_rate_pct", "flights_with_arrival_status", "delay_rate_pct", "cancelled_carrier_A", "cancelled_weather_B", "cancelled_nas_C", "cancelled_security_D", "winter_season", "airports_basis"], rows)
def wcond(months): return " or ".join(f"(year(fd)={y} and month(fd)={m})" for y, m in months)
rows = []
groups = [(ws, ws, mo) for ws, mo in WINTERS.items()]
groups.append(("pooled_2022-23_to_2025-26", "pooled", sum(WINTERS.values(), ())))
groups.append(("pooled_2023-24_to_2025-26", "pooled", sum([WINTERS[k] for k in ("2023-24", "2024-25", "2025-26")], ())))
for o in A39:
    for label, kind, months in groups:
        r = con.execute(f"select count(*), sum(canc), count(late), sum(late), sum((cc='B')::int) from f where Origin='{o}' and ({wcond(months)})").fetchone()
        rows.append([o, A39[o], label, r[0], int(r[1]), pct(r[1], r[0]), int(r[4]), pct(r[4], r[1]), pct(r[4], r[0]), r[2], pct(r[3], r[2]), "39 airports (origin); winter = 1 Dec to end of Feb"])
w("tables/winter_cancellations_by_airport_and_season.csv",
  ["airport_code", "airport", "winter_season", "scheduled_flights", "cancelled", "cancel_rate_pct", "weather_coded_cancelled_B", "weather_share_of_cancellations_pct", "weather_cancel_rate_pct", "flights_with_arrival_status", "delay_rate_pct", "airports_basis"], rows)
