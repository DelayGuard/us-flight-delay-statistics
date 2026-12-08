#!/usr/bin/env python3
"""INDEPENDENT checker. Different code and different raw data from build_release.py.

- Raw data: fresh BTS PREZIP zips downloaded straight from transtats.bts.gov (not the box parquet files).
- Code: pandas/numpy only (no DuckDB, no shared helpers, no shared SQL). Bands, windows, winters, floors
  and rounding are re-implemented here from the written definitions in DATA-DICTIONARY.md.
- It recomputes EVERY row and EVERY numeric/text cell of the release CSVs and compares:
    counts: exact equality; rates: |published - exact| <= 0.005 percentage points (exact = 100*k/n).
Usage: python3 check_independent.py ZIP_DIR RELEASE_REPO_DIR OUT_JSON
"""
import glob, io, json, os, sys, zipfile
import numpy as np, pandas as pd

ZIPS, REPO, OUTJ = sys.argv[1:4]
COLS = ["FlightDate", "Reporting_Airline", "Origin", "CRSDepTime", "Cancelled", "Diverted", "ArrDel15", "CancellationCode"]
frames = []
for z in sorted(glob.glob(os.path.join(ZIPS, "bts_*.zip"))):
    with zipfile.ZipFile(z) as zf:
        nm = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
        d = pd.read_csv(zf.open(nm), usecols=COLS, parse_dates=["FlightDate"], dtype={"CRSDepTime": "float32", "Cancelled": "float32", "Diverted": "float32", "ArrDel15": "float32", "Reporting_Airline": str, "Origin": str, "CancellationCode": str})
    d["src"] = os.path.basename(z)
    for c_ in ("Reporting_Airline", "Origin", "CancellationCode"): d[c_] = d[c_].fillna("").astype("category")
    frames.append(d)
cats = {c_: sorted(set().union(*[set(d[c_].cat.categories) for d in frames])) for c_ in ("Reporting_Airline", "Origin", "CancellationCode")}
for d in frames:
    for c_ in cats: d[c_] = pd.Categorical(d[c_].astype(str), categories=cats[c_])
raw = pd.concat(frames, ignore_index=True)
raw["date"] = raw["FlightDate"]; del raw["FlightDate"]
raw["canc"] = raw["Cancelled"].fillna(0).astype(int)
raw["late"] = raw["ArrDel15"]
raw["dep"] = raw["CRSDepTime"].astype("Int64")
raw["cc"] = raw["CancellationCode"]; del raw["CancellationCode"]

del frames
print("fresh raw rows", len(raw), "files", raw["src"].nunique(), flush=True)
A39 = pd.read_csv(os.path.join(REPO, "data-site", "delayguard-airport-delay-rates.csv"))["airport_code"].tolist()
r39 = raw[raw["Origin"].isin(A39)]
STUDY = (raw["date"] >= "2023-01-01") & (raw["date"] <= "2025-12-31")
res = {}  # dataset -> list of check dicts

def agg(df, by=None):
    g = df.groupby(by, observed=True) if by is not None else None
    if g is None:
        return pd.Series(dict(sched=len(df), canc=int(df.canc.sum()), arr=int(df.late.notna().sum()), late=int(df.late.fillna(0).sum())))
    out = g.agg(sched=("canc", "size"), canc=("canc", "sum"), arr=("late", "count"), late=("late", "sum"))
    return out

def rate(k, n): return 100.0 * k / n if n else np.nan

class Chk:
    def __init__(self, ds, name): self.ds, self.name, self.cells, self.bad, self.rows = ds, name, 0, [], 0
    def num(self, key, col, got, exp, kind):
        self.cells += 1
        if pd.isna(exp) and (got == "" or pd.isna(got)): return
        g = float(got)
        ok = (g == exp) if kind == "count" else abs(g - exp) <= 0.005 + 1e-9
        if not ok: self.bad.append((key, col, got, exp))
    def txt(self, key, col, got, exp):
        self.cells += 1
        if str(got) != str(exp): self.bad.append((key, col, got, exp))
    def done(self):
        r = dict(file=self.name, rows=self.rows, cells=self.cells, mismatches=len(self.bad), examples=[list(map(str, b)) for b in self.bad[:8]])
        res.setdefault(self.ds, []).append(r); print(self.ds, self.name, "rows", self.rows, "cells", self.cells, "mismatches", len(self.bad), flush=True)

def load(p): return pd.read_csv(os.path.join(REPO, p), dtype=str, keep_default_na=False)

BAND_EDGES = [0, 600, 800, 1000, 1200, 1400, 1600, 1800, 2000, 10000]
def band_ix(dep): return np.searchsorted(BAND_EDGES, dep.astype(float), side="right") - 1   # 0..8

# ---------------------------------------------------------------- A. time of day
c = load("time_of_day/delay_rate_by_departure_band_all_airports.csv"); ch = Chk("time_of_day", "delay_rate_by_departure_band_all_airports.csv")
s = raw[STUDY].copy(); s["b"] = band_ix(s["dep"])
tab = {i: agg(s[s.b == i]) for i in range(9)}
tab[9] = agg(s[s.dep < 800]); tab[10] = agg(s[s.dep >= 2000]); tab[11] = agg(s)
for i, r in c.iterrows():
    t = tab[i]; ch.rows += 1; k = r["departure_band"]
    ch.num(k, "flights_with_arrival_status", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "flights_arrived_15_plus_late", r["flights_arrived_15_plus_late"], t.late, "count"); ch.num(k, "delay_rate_pct", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.done()
c = load("time_of_day/delay_rate_by_departure_hour_all_airports.csv"); ch = Chk("time_of_day", "delay_rate_by_departure_hour_all_airports.csv")
s["h"] = np.minimum((s["dep"] // 100).astype(int), 23); hh = agg(s, "h")
for _, r in c.iterrows():
    t = hh.loc[int(r["scheduled_hour_local"])]; ch.rows += 1; k = r["hour_label"]
    ch.num(k, "flights", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "late", r["flights_arrived_15_plus_late"], t.late, "count"); ch.num(k, "rate", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.done()
s39 = s[s["Origin"].isin(A39)]
cell = s39.groupby(["Origin", "h"], observed=True).agg(n=("late", "count"), d=("late", "sum")).reset_index()
cell["keep"] = cell.n >= 100
def roll(h0, h1, floor):
    x = cell[(cell.h >= h0) & (cell.h <= h1)]
    if floor: x = x[x.keep]
    return int(x.n.sum()), int(x.d.sum())
c = load("time_of_day/delay_rate_by_departure_hour_39_airports.csv"); ch = Chk("time_of_day", "delay_rate_by_departure_hour_39_airports.csv")
for _, r in c.iterrows():
    h = int(r["scheduled_hour_local"]); k = r["hour_label"]; ch.rows += 1
    for fl, cols in [(False, ("flights_all_cells", "late_all_cells", "delay_rate_pct_all_cells")), (True, ("flights_after_100_flight_floor", "late_after_100_flight_floor", "delay_rate_pct_after_100_flight_floor"))]:
        n, d = roll(h, h, fl); ch.num(k, cols[0], r[cols[0]], n, "count"); ch.num(k, cols[1], r[cols[1]], d, "count"); ch.num(k, cols[2], r[cols[2]], rate(d, n), "rate")
ch.done()
c = load("time_of_day/delay_rate_by_departure_band_39_airports.csv"); ch = Chk("time_of_day", "delay_rate_by_departure_band_39_airports.csv")
spans = [(0, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19), (20, 23), (0, 7), (20, 23), (0, 23)]
for i, r in c.iterrows():
    ch.rows += 1; k = r["departure_band"]
    for fl, cols in [(False, ("flights_all_cells", "late_all_cells", "delay_rate_pct_all_cells")), (True, ("flights_after_100_flight_floor", "late_after_100_flight_floor", "delay_rate_pct_after_100_flight_floor"))]:
        n, d = roll(*spans[i], fl); ch.num(k, cols[0], r[cols[0]], n, "count"); ch.num(k, cols[1], r[cols[1]], d, "count"); ch.num(k, cols[2], r[cols[2]], rate(d, n), "rate")
ch.done()
c = load("time_of_day/morning_vs_evening_by_airport.csv"); ch = Chk("time_of_day", "morning_vs_evening_by_airport.csv")
for _, r in c.iterrows():
    o = r["airport_code"]; x = s39[s39["Origin"] == o]; ch.rows += 1; got = {}
    for nm, lo, hi in [("before_10_am", 0, 9), ("after_4_pm", 16, 23)]:
        y = x[(x.h >= lo) & (x.h <= hi)]; cl = y.groupby("h").late.agg(["count", "sum"])
        for tag, fl in [("all_cells", 0), ("after_floor", 100)]:
            z = cl[cl["count"] >= fl]; n, d = int(z["count"].sum()), int(z["sum"].sum()); got[(nm, tag)] = round(rate(d, n), 2)
            ch.num(o, f"flights_{nm}_{tag}", r[f"flights_{nm}_{tag}"], n, "count"); ch.num(o, f"late_{nm}_{tag}", r[f"late_{nm}_{tag}"], d, "count"); ch.num(o, f"rate_{nm}_{tag}", r[f"delay_rate_pct_{nm}_{tag}"], rate(d, n), "rate")
    for tag in ("all_cells", "after_floor"): ch.num(o, "gap_" + tag, r["gap_points_" + tag], got[("after_4_pm", tag)] - got[("before_10_am", tag)], "rate")
ch.done()

# ---------------------------------------------------------------- B. shutdown 2025
W = {"lapse": ("2025-10-01", "2025-11-12"), "same2024": ("2024-10-01", "2024-11-12"), "pre": ("2025-09-03", "2025-09-30"), "red": ("2025-11-07", "2025-11-16"), "red24": ("2024-11-07", "2024-11-16")}
def win(df, k): a, b = W[k]; return df[(df["date"] >= a) & (df["date"] <= b)]
WA = {k: agg(win(r39, k), "Origin") for k in W}
c = load("shutdown_2025/shutdown_2025_by_airport.csv"); ch = Chk("shutdown_2025", "shutdown_2025_by_airport.csv")
for _, r in c.iterrows():
    o = r["airport_code"]; ch.rows += 1
    for tag, k in [("1oct_12nov_2025", "lapse"), ("1oct_12nov_2024", "same2024"), ("3_30sep_2025", "pre")]:
        t = WA[k].loc[o]
        ch.num(o, "sched_" + tag, r["scheduled_" + tag], t.sched, "count"); ch.num(o, "canc_" + tag, r["cancelled_" + tag], t.canc, "count"); ch.num(o, "cr_" + tag, r["cancel_rate_pct_" + tag], rate(t.canc, t.sched), "rate")
        ch.num(o, "arr_" + tag, r["flights_arrival_status_" + tag], t.arr, "count"); ch.num(o, "late_" + tag, r["late_" + tag], t.late, "count"); ch.num(o, "dr_" + tag, r["delay_rate_pct_" + tag], rate(t.late, t.arr), "rate")
    ch.num(o, "cancel_change", r["cancel_change_points"], round(rate(WA["lapse"].loc[o].canc, WA["lapse"].loc[o].sched), 2) - round(rate(WA["same2024"].loc[o].canc, WA["same2024"].loc[o].sched), 2), "rate")
    ch.num(o, "delay_change", r["delay_change_points"], round(rate(WA["lapse"].loc[o].late, WA["lapse"].loc[o].arr), 2) - round(rate(WA["same2024"].loc[o].late, WA["same2024"].loc[o].arr), 2), "rate")
# rank: 1 = largest increase; check ordering is non-increasing and ranks are 1..39
chg = pd.Series(c["cancel_change_points"].astype(float).round(2).values); ch.cells += 1
exp_rank = chg.rank(method="min", ascending=False).astype(int).tolist()
if c["rank_by_cancel_change"].astype(int).tolist() != exp_rank or chg.tolist() != sorted(chg.tolist(), reverse=True): ch.bad.append(("rank", "competition rank by cancel change", "", ""))
ORDER = set("ANC ATL BOS BWI CLT CVG DAL DCA DEN DFW DTW EWR FLL HNL HOU IAD IAH IND JFK LAS LAX LGA MCO MDW MEM MIA MSP OAK ONT ORD PDX PHL PHX SAN SDF SEA SFO SLC TEB TPA".split())
for _, r in c.iterrows(): ch.txt(r["airport_code"], "in_order", r["in_faa_7_nov_2025_reduction_order"], "yes" if r["airport_code"] in ORDER else "no")
ch.done()
c = load("shutdown_2025/shutdown_2025_faa_reduction_window_by_airport.csv"); ch = Chk("shutdown_2025", "shutdown_2025_faa_reduction_window_by_airport.csv")
for _, r in c.iterrows():
    o = r["airport_code"]; ch.rows += 1
    for tag, k in [("7_16nov_2025", "red"), ("7_16nov_2024", "red24")]:
        t = WA[k].loc[o]
        ch.num(o, "sched_" + tag, r["scheduled_" + tag], t.sched, "count"); ch.num(o, "canc_" + tag, r["cancelled_" + tag], t.canc, "count"); ch.num(o, "cr_" + tag, r["cancel_rate_pct_" + tag], rate(t.canc, t.sched), "rate")
        ch.num(o, "arr_" + tag, r["flights_arrival_status_" + tag], t.arr, "count"); ch.num(o, "late_" + tag, r["late_" + tag], t.late, "count"); ch.num(o, "dr_" + tag, r["delay_rate_pct_" + tag], rate(t.late, t.arr), "rate")
    a, b = WA["red"].loc[o], WA["red24"].loc[o]
    ch.num(o, "cancel_change", r["cancel_change_points"], round(rate(a.canc, a.sched), 2) - round(rate(b.canc, b.sched), 2), "rate"); ch.num(o, "delay_change", r["delay_change_points"], round(rate(a.late, a.arr), 2) - round(rate(b.late, b.arr), 2), "rate")
    ch.txt(o, "in_order", r["in_faa_7_nov_2025_reduction_order"], "yes" if o in ORDER else "no")
ch.done()
c = load("shutdown_2025/shutdown_2025_windows_summary.csv"); ch = Chk("shutdown_2025", "shutdown_2025_windows_summary.csv")
idmap = {"lapse": "lapse", "same_dates_2024": "same2024", "pre_shutdown": "pre", "reduction": "red", "reduction_2024": "red24"}
for _, r in c.iterrows():
    base = r39 if r["basis"] == "39_airports" else raw; t = agg(win(base, idmap[r["window_id"]])); k = r["basis"] + "/" + r["window_id"]; ch.rows += 1
    ch.txt(k, "from", r["from_date"], W[idmap[r["window_id"]]][0]); ch.txt(k, "to", r["to_date"], W[idmap[r["window_id"]]][1])
    ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate")
    ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "late", r["flights_arrived_15_plus_late"], t.late, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.done()
c = load("shutdown_2025/shutdown_2025_monthly_all_us_airports.csv"); ch = Chk("shutdown_2025", "shutdown_2025_monthly_all_us_airports.csv")
for _, r in c.iterrows():
    x = raw[(raw.date.dt.year == int(r["year"])) & (raw.date.dt.month == int(r["month"]))]; t = agg(x); k = f'{r["year"]}-{r["month"]}'; ch.rows += 1
    ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate")
    ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "late", r["flights_arrived_15_plus_late"], t.late, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.done()

# ---------------------------------------------------------------- C. v1 fixes + existing published tables
c = load("tables/airport_delay_and_cancellation_rates_39_airports.csv"); ch = Chk("v1_fixes", "airport_delay_and_cancellation_rates_39_airports.csv")
for _, r in c.iterrows():
    o = r["airport_code"]; x = raw[raw["Origin"] == o]; a = x[(x.date >= "2023-01-01") & (x.date <= "2025-12-31")]; b = x[x.date.dt.year.isin([2024, 2025])]; ch.rows += 1
    ch.num(o, "sched_23_25", r["scheduled_flights_2023_2025"], len(a), "count"); ch.num(o, "arr", r["flights_with_arrival_status_2023_2025"], a.late.count(), "count"); ch.num(o, "dr", r["delay_rate_pct_2023_2025"], rate(a.late.sum(), a.late.count()), "rate")
    ch.num(o, "sched_24_25", r["scheduled_flights_2024_2025"], len(b), "count"); ch.num(o, "canc", r["cancelled_2024_2025"], b.canc.sum(), "count"); ch.num(o, "cr", r["cancel_rate_pct_2024_2025"], rate(b.canc.sum(), len(b)), "rate")
ch.done()
# data-site airport CSV (published v1, byte-identical to the live page file)
c = load("data-site/delayguard-airport-delay-rates.csv"); ch = Chk("v1_fixes", "data-site/delayguard-airport-delay-rates.csv")
for _, r in c.iterrows():
    o = r["airport_code"]; x = raw[raw["Origin"] == o]; a = x[(x.date >= "2023-01-01") & (x.date <= "2025-12-31")]; b = x[x.date.dt.year.isin([2024, 2025])]; ch.rows += 1
    ch.num(o, "arr", r["flights_delay_window"], a.late.count(), "count"); ch.num(o, "dr", r["delay_rate_pct"], rate(a.late.sum(), a.late.count()), "rate")
    if r["cancel_rate_pct"] != "": ch.num(o, "cr", r["cancel_rate_pct"], rate(b.canc.sum(), len(b)), "rate")
ch.done()
c = load("data-site/delayguard-airline-delay-cancellation-rates.csv"); ch = Chk("v1_fixes", "data-site/delayguard-airline-delay-cancellation-rates.csv")
AL = {"Delta Air Lines": "DL", "United Airlines": "UA", "Southwest Airlines": "WN", "Alaska Airlines": "AS", "Allegiant Air": "G4", "American Airlines": "AA", "JetBlue Airways": "B6", "Frontier Airlines": "F9", "Spirit Airlines": "NK", "Hawaiian Airlines": "HA"}
for _, r in c.iterrows():
    x = raw[raw["Reporting_Airline"] == AL[r["airline"]]]; a = x[(x.date >= "2023-01-01") & (x.date <= "2025-12-31")]; b = x[x.date.dt.year.isin([2024, 2025])]; ch.rows += 1; o = r["airline"]
    ch.num(o, "arr", r["flights_delay_window"], a.late.count(), "count"); ch.num(o, "dr", r["delay_rate_pct"], rate(a.late.sum(), a.late.count()), "rate"); ch.num(o, "cr", r["cancel_rate_pct"], rate(b.canc.sum(), len(b)), "rate")
ch.done()
# data-site time-patterns: hour rows (floor rule), weekday and month rows
c = load("data-site/delayguard-time-patterns.csv"); ch = Chk("v1_fixes", "data-site/delayguard-time-patterns.csv")
ss = s39.copy(); ss["dow"] = ss.date.dt.dayofweek + 1; ss["mo"] = ss.date.dt.month
def lab(h): return f"{(h % 12) or 12} {'AM' if h < 12 else 'PM'}"
import calendar
for _, r in c.iterrows():
    d, v = r["dimension"], r["value"]; ch.rows += 1; k = d + "/" + v
    if d == "scheduled_hour":
        h = [i for i in range(24) if lab(i) == v][0]; n, dd = roll(h, h, True)
    elif d == "weekday":
        x = ss[ss.dow == list(calendar.day_name).index(v) + 1]; cl = x.groupby(["Origin", "h"], observed=True).late.count(); n, dd = int(x.late.count()), int(x.late.sum())
    else:
        x = ss[ss.mo == list(calendar.month_name).index(v)]; n, dd = int(x.late.count()), int(x.late.sum())
    ch.num(k, "flights", r["flights"], n, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(dd, n), "rate")
    if d == "month":
        y = raw[(raw.Origin.isin(A39)) & (raw.date.dt.year.isin([2024, 2025])) & (raw.date.dt.month == list(calendar.month_name).index(v))]; ch.num(k, "cr", r["cancel_rate_pct"], rate(y.canc.sum(), len(y)), "rate")
ch.done()
# Thanksgiving
def thx(y):
    d = pd.Timestamp(y, 11, 1); off = (3 - d.dayofweek) % 7; return d + pd.Timedelta(days=off + 21)
for suf, base in [("", r39), ("_all_airports", raw)]:
    c = load(f"tables/thanksgiving_week_by_day{suf}.csv"); ch = Chk("v1_fixes", f"thanksgiving_week_by_day{suf}.csv")
    for _, r in c.iterrows():
        day = pd.Timestamp(r["flight_date"]); y = int(r["year"]); x = base[base.date == day]; t = agg(x); k = r["flight_date"]; ch.rows += 1
        ch.num(k, "dfT", r["days_from_thanksgiving"], (day - thx(y)).days, "count"); ch.txt(k, "wd", r["weekday"], day.day_name())
        ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate"); ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
    ch.cells += 1
    if len(c) != 24 or set(c.flight_date.str[:4].astype(int)) != {2023, 2024, 2025}: ch.bad.append(("rows", "count", len(c), 24))
    ch.done()
    c = load(f"tables/thanksgiving_week_by_year{suf}.csv"); ch = Chk("v1_fixes", f"thanksgiving_week_by_year{suf}.csv")
    for _, r in c.iterrows():
        t0 = thx(int(r["year"])); x = base[(base.date >= t0 - pd.Timedelta(days=3)) & (base.date <= t0 + pd.Timedelta(days=4))]; t = agg(x); k = r["year"]; ch.rows += 1
        ch.txt(k, "date", r["thanksgiving_date"], t0.strftime("%Y-%m-%d")); ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate"); ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
    ch.done()
c = load("tables/thanksgiving_week_by_airport.csv"); ch = Chk("v1_fixes", "thanksgiving_week_by_airport.csv")
tw = raw[raw.date.isin([t + pd.Timedelta(days=i) for t in map(thx, (2023, 2024, 2025)) for i in range(-3, 5)])]
for _, r in c.iterrows():
    t = agg(tw[tw["Origin"] == r["airport_code"]]); k = r["airport_code"]; ch.rows += 1
    ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate"); ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.done()
# Winter
WS = {"2022-23": [(2022, 12), (2023, 1), (2023, 2)], "2023-24": [(2023, 12), (2024, 1), (2024, 2)], "2024-25": [(2024, 12), (2025, 1), (2025, 2)], "2025-26": [(2025, 12), (2026, 1), (2026, 2)]}
c = load("tables/winter_cancellations_by_month.csv"); ch = Chk("v1_fixes", "winter_cancellations_by_month.csv")
for _, r in c.iterrows():
    y, m = int(r["year"]), int(r["month"]); x = r39[(r39.date.dt.year == y) & (r39.date.dt.month == m)]; t = agg(x); k = f"{y}-{m:02d}"; ch.rows += 1
    ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate"); ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
    for code, col in [("A", "cancelled_carrier_A"), ("B", "cancelled_weather_B"), ("C", "cancelled_nas_C"), ("D", "cancelled_security_D")]: ch.num(k, col, r[col], (x.cc == code).sum(), "count")
    ch.txt(k, "season", r["winter_season"], [s_ for s_, mm in WS.items() if (y, m) in mm][0])
ch.done()
c = load("tables/winter_cancellations_by_airport_and_season.csv"); ch = Chk("v1_fixes", "winter_cancellations_by_airport_and_season.csv")
def months_of(label):
    if label in WS: return WS[label]
    if label == "pooled_2022-23_to_2025-26": return sum(WS.values(), [])
    return sum([WS[k] for k in ("2023-24", "2024-25", "2025-26")], [])
for _, r in c.iterrows():
    o, lbl = r["airport_code"], r["winter_season"]; mm = set(months_of(lbl)); x = raw[(raw["Origin"] == o)]; x = x[[(a, b) in mm for a, b in zip(x.date.dt.year, x.date.dt.month)]]; t = agg(x); k = f"{o}/{lbl}"; ch.rows += 1
    wb = int((x.cc == "B").sum())
    ch.num(k, "sched", r["scheduled_flights"], t.sched, "count"); ch.num(k, "canc", r["cancelled"], t.canc, "count"); ch.num(k, "cr", r["cancel_rate_pct"], rate(t.canc, t.sched), "rate")
    ch.num(k, "wB", r["weather_coded_cancelled_B"], wb, "count"); ch.num(k, "wshare", r["weather_share_of_cancellations_pct"], rate(wb, t.canc), "rate"); ch.num(k, "wrate", r["weather_cancel_rate_pct"], rate(wb, t.sched), "rate")
    ch.num(k, "arr", r["flights_with_arrival_status"], t.arr, "count"); ch.num(k, "dr", r["delay_rate_pct"], rate(t.late, t.arr), "rate")
ch.cells += 1
if len(c) != 234: ch.bad.append(("rows", "count", len(c), 234))
ch.done()
json.dump(res, open(OUTJ, "w"), indent=1)
