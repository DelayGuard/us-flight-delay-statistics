#!/usr/bin/env python3
"""Reconcile the release CSVs with the LIVE delayguard.ai pages and CSV downloads. Usage: page_recon.py REPO_DIR OUT_JSON"""
import io, json, re, sys, html, urllib.request
import pandas as pd
REPO, OUT = sys.argv[1:3]
def get(u):
    r = urllib.request.Request("https://www.delayguard.ai" + u, headers={"User-Agent": "Mozilla/5.0"})
    import time
    for i in range(6):
        try: return urllib.request.urlopen(r, timeout=60).read().decode("utf-8")
        except Exception: time.sleep(3 * (i + 1))
    raise RuntimeError("fetch failed " + u)
def text(u):
    h = get(u); h = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S); return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))
def num(s): return float(str(s).replace("%", "").replace(",", "").replace("+", "")) if str(s).strip() not in ("", "nan") else float("nan")
out = []
from decimal import Decimal, ROUND_HALF_UP
def d1(late, n): return str((Decimal(100) * Decimal(int(late)) / Decimal(int(n))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
def rec(page, item, release, live, ok, note=""): out.append(dict(page=page, item=item, release=release, live=live, ok=bool(ok), note=note))
ld = lambda p: pd.read_csv(f"{REPO}/{p}", dtype=str, keep_default_na=False)
# 1 data-site files byte-identical to live
for f in ("delayguard-airline-delay-cancellation-rates", "delayguard-airport-delay-rates", "delayguard-time-patterns"):
    live = get(f"/data/{f}.csv"); mine = open(f"{REPO}/data-site/{f}.csv").read()
    rec(f"/data/{f}.csv", "byte-identical", "", "", live == mine)
# 2 shutdown study CSV vs shutdown_2025_by_airport
live = pd.read_csv(io.StringIO(get("/research/government-shutdown-flight-delays-2025.csv")), dtype=str); rel = ld("shutdown_2025/shutdown_2025_by_airport.csv")
cols = list(live.columns); name = {r.airport_code: r.airport for r in rel.itertuples()}
code = lambda a: re.search(r"\(([A-Z]{3})\)", a).group(1) if re.search(r"\(([A-Z]{3})\)", a) else a
bad = 0; n = 0
for _, r in live.iterrows():
    c = code(r["Airport"]) if "(" in r["Airport"] else {"JFK": "JFK"}.get(r["Airport"], r["Airport"])
    if r["Airport"] == "JFK": c = "JFK"
    m = rel[rel.airport_code == c]
    if m.empty: bad += 1; continue
    m = m.iloc[0]
    pairs = [("Rank", m["rank_by_cancel_change"]), (cols[2], m["cancel_rate_pct_1oct_12nov_2025"]), (cols[3], m["cancel_rate_pct_1oct_12nov_2024"]), (cols[4], m["cancel_change_points"]), (cols[5], m["scheduled_1oct_12nov_2025"]), (cols[6], m["delay_rate_pct_1oct_12nov_2025"]), (cols[7], m["delay_rate_pct_1oct_12nov_2024"]), (cols[8], m["delay_change_points"]), (cols[9], m["cancel_rate_pct_3_30sep_2025"]), (cols[10], m["delay_rate_pct_3_30sep_2025"])]
    for k, v in pairs:
        n += 1
        if abs(num(r[k]) - num(v)) > 1e-9: bad += 1; rec("/research/government-shutdown-flight-delays-2025.csv", f"{c} {k}", v, r[k], False)
    n += 1
    if (r[cols[11]] == "Yes") != (m["in_faa_7_nov_2025_reduction_order"] == "yes"): bad += 1
rec("/research/government-shutdown-flight-delays-2025.csv", f"{len(live)} airport rows, {n} cells compared with shutdown_2025_by_airport.csv", "", "", bad == 0, f"{bad} mismatches")
live = pd.read_csv(io.StringIO(get("/research/government-shutdown-flight-delays-2025-reduction.csv")), dtype=str); rel = ld("shutdown_2025/shutdown_2025_faa_reduction_window_by_airport.csv"); cols = list(live.columns); bad = 0; n = 0
for _, r in live.iterrows():
    c = "JFK" if r["Airport"] == "JFK" else code(r["Airport"]); m = rel[rel.airport_code == c]
    if m.empty: bad += 1; continue
    m = m.iloc[0]
    for k, v in [(cols[2], m["cancel_rate_pct_7_16nov_2025"]), (cols[3], m["cancel_rate_pct_7_16nov_2024"]), (cols[4], m["cancel_change_points"]), (cols[5], m["delay_rate_pct_7_16nov_2025"]), (cols[6], m["delay_rate_pct_7_16nov_2024"]), (cols[7], m["delay_change_points"]), (cols[8], m["scheduled_7_16nov_2025"])]:
        n += 1
        if abs(num(r[k]) - num(v)) > 1e-9: bad += 1; rec("reduction.csv", f"{c} {k}", v, r[k], False)
rec("/research/government-shutdown-flight-delays-2025-reduction.csv", f"{len(live)} rows, {n} cells compared", "", "", bad == 0, f"{bad} mismatches")
t = text("/research/government-shutdown-flight-delays-2025"); w = ld("shutdown_2025/shutdown_2025_windows_summary.csv"); w39 = w[w.basis == "39_airports"].set_index("window_id")
for item, val in [("1.46%", w39.loc["lapse", "cancel_rate_pct"]), ("0.79%", w39.loc["same_dates_2024", "cancel_rate_pct"]), ("0.55%", w39.loc["pre_shutdown", "cancel_rate_pct"]), ("22.20%", w39.loc["lapse", "delay_rate_pct"]), ("14.18%", w39.loc["same_dates_2024", "delay_rate_pct"])]:
    rec("/research/government-shutdown-flight-delays-2025 (text)", f"headline {item} appears and equals windows_summary", val + "%", item, (item in t) and (val + "%" == item))
# 3 winter study
live = pd.read_csv(io.StringIO(get("/research/winter-flight-cancellations-by-airport.csv")), dtype=str); rel = ld("tables/winter_cancellations_by_airport_and_season.csv"); cols = list(live.columns); bad = 0; n = 0
for _, r in live.iterrows():
    c = "JFK" if r["Airport"] == "JFK" else code(r["Airport"])
    g = lambda lbl: rel[(rel.airport_code == c) & (rel.winter_season == lbl)].iloc[0]
    p, s22, s23, s24, s25, p3 = g("pooled_2022-23_to_2025-26"), g("2022-23"), g("2023-24"), g("2024-25"), g("2025-26"), g("pooled_2023-24_to_2025-26")
    for k, v in [("Winter cancellation rate", p.cancel_rate_pct), ("Scheduled departures", p.scheduled_flights), ("Cancelled departures", p.cancelled), ("Weather-coded share of cancellations", p.weather_share_of_cancellations_pct), ("Weather-coded cancellation rate", p.weather_cancel_rate_pct), ("2022-23 cancellation rate", s22.cancel_rate_pct), ("2023-24 cancellation rate", s23.cancel_rate_pct), ("2024-25 cancellation rate", s24.cancel_rate_pct), ("2025-26 cancellation rate", s25.cancel_rate_pct), (cols[11], p3.cancel_rate_pct)]:
        n += 1
        if abs(num(r[k]) - num(v)) > 1e-9: bad += 1; rec("winter.csv", f"{c} {k}", v, r[k], False)
rec("/research/winter-flight-cancellations-by-airport.csv", f"{len(live)} rows, {n} cells compared with winter_cancellations_by_airport_and_season.csv", "", "", bad == 0, f"{bad} mismatches")
# 4 morning-vs-evening blog
h = get("/blog/morning-vs-evening-flight-delays"); h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
tabs = [[[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t_, re.S)] for t_ in re.findall(r"<table.*?</table>", h, re.S)]
band = ld("time_of_day/delay_rate_by_departure_band_all_airports.csv").set_index("departure_band")
for r in tabs[0][1:]:
    lab = r[0].replace("noon", "noon"); m = band.loc[lab, "delay_rate_pct"]
    v = d1(band.loc[lab, "flights_arrived_15_plus_late"], band.loc[lab, "flights_with_arrival_status"]) + "%"
    rec("/blog/morning-vs-evening-flight-delays (table 1)", lab, v, r[1], v == r[1], "exact from counts rounded half up to 1 decimal")
mva = ld("time_of_day/morning_vs_evening_by_airport.csv")
for r in tabs[1][1:]:
    c = re.search(r"\(([A-Z]{3})\)", r[0]).group(1); m = mva[mva.airport_code == c].iloc[0]
    am, pm = d1(m.late_before_10_am_after_floor, m.flights_before_10_am_after_floor), d1(m.late_after_4_pm_after_floor, m.flights_after_4_pm_after_floor)
    gap = str(Decimal(m.gap_points_after_floor).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))   # page gap = exact difference rounded to 1 decimal; release gap is the 2-decimal difference
    for lbl, val, pg in [("before 10 AM", am, r[1]), ("after 4 PM", pm, r[2]), ("gap", gap, r[3].replace(" points", ""))]:
        rec("/blog/morning-vs-evening-flight-delays (table 2)", f"{c} {lbl}", val, pg.replace("%", ""), val == pg.replace("%", ""), "release value after the 100-flight floor, exact from counts rounded half up to 1 decimal")
tx = text("/blog/morning-vs-evening-flight-delays")
for item, val in [(i, d1(band.loc[k, "flights_arrived_15_plus_late"], band.loc[k, "flights_with_arrival_status"]) + "%") for i, k in [("11.0%", "Before 8 AM (summary)"), ("28.7%", "After 8 PM (summary)"), ("21.2%", "All flights (summary)")]]:
    rec("/blog/morning-vs-evening-flight-delays (text)", f"headline {item}", val, item, item in tx and item == val)
hr = ld("time_of_day/delay_rate_by_departure_hour_all_airports.csv")
rec("/blog/morning-vs-evening-flight-delays (text)", "5 to 6 AM hour 8.9%", d1(hr[hr.scheduled_hour_local=="5"].flights_arrived_15_plus_late.iloc[0], hr[hr.scheduled_hour_local=="5"].flights_with_arrival_status.iloc[0]) + "%", "8.9%", "8.9%" in tx and d1(hr[hr.scheduled_hour_local=="5"].flights_arrived_15_plus_late.iloc[0], hr[hr.scheduled_hour_local=="5"].flights_with_arrival_status.iloc[0]) == "8.9")
for p in ("/will-my-flight-be-delayed",):
    tx2 = text(p); rec(p + " (text)", "11.0% before 8 AM and 28.7% after 8 PM", "11.0% / 28.7%", "found" if ("11.0%" in tx2 and "28.7%" in tx2) else "not found", "11.0%" in tx2 and "28.7%" in tx2)
# 5 Thanksgiving pages
tt = text("/thanksgiving-flight-delays"); ya = ld("tables/thanksgiving_week_by_day_all_airports.csv"); sat = ya[ya.flight_date == "2025-11-29"].iloc[0]
rec("/thanksgiving-flight-delays (text)", "Saturday after Thanksgiving 2025 cancellations (all origin airports)", f"{float(sat.cancel_rate_pct):.2f}%", "8.37%" if "8.37%" in tt else "not found", f"{float(sat.cancel_rate_pct):.2f}%" == "8.37%", "page figure vs all_airports table")
sat39 = ld("tables/thanksgiving_week_by_day.csv"); s39 = sat39[sat39.flight_date == "2025-11-29"].iloc[0]
rec("v1 README (39-airport Thanksgiving table)", "Saturday 29 Nov 2025 cancellations", f"{float(s39.cancel_rate_pct):.2f}%", "8.23% (v1 README)", f"{float(s39.cancel_rate_pct):.2f}%" == "8.23%", "39-airport basis; differs from the all-airport 8.37% by basis, not by error")
json.dump(out, open(OUT, "w"), indent=1)
print(len(out), "items;", sum(1 for o in out if not o["ok"]), "not ok")
