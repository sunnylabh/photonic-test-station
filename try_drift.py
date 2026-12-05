"""Simulate 4 weeks of production with a slow drift, then catch it."""
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from instruments import FakeChip
from station import test_chip
from db import connect, save_result

if os.path.exists("drift.db"):
    os.remove("drift.db")
conn = connect("drift.db")

rng = np.random.default_rng(7)
start = date(2026, 11, 1)

for day in range(28):
    drift = 0.03 * max(0, day - 14)          # from day 14, Vπ creeps up 0.03 V/day
    for c in range(1, 6):                    # 5 chips tested per day
        chip = FakeChip(f"D{day:02d}-C{c}", rng=rng, v_pi_mean=4.0 + drift)
        record = test_chip(chip, rng=rng)
        record["wafer"] = f"D{day:02d}"
        save_result(conn, record, tested_at=(start + timedelta(days=day)).isoformat())

daily = pd.read_sql("""
    SELECT tested_at AS day,
           AVG(v_pi)                     AS mean_v_pi,
           SUM(result = 'FAIL')          AS fails
    FROM test_runs
    GROUP BY tested_at
    ORDER BY tested_at
""", conn)
conn.close()

baseline = daily["mean_v_pi"].iloc[:7]
center = baseline.mean()
sigma = baseline.std()
ucl, lcl = center + 3 * sigma, center - 3 * sigma

daily["alarm"] = (daily["mean_v_pi"] > ucl) | (daily["mean_v_pi"] < lcl)
print(daily.to_string())

first_alarm = daily[daily["alarm"]].index.min()
first_fail = daily[daily["fails"] > 0].index.min()
print(f"\nFirst control-chart alarm: day {first_alarm}")
print(f"First chip failing spec:   day {first_fail}")

x = daily.index
plt.plot(x, daily["mean_v_pi"], "o-", label="daily mean Vπ")
plt.plot(x[daily["alarm"]], daily["mean_v_pi"][daily["alarm"]], "ro", markersize=10, label="alarm")
plt.axhline(center, color="green", label="centre line")
plt.axhline(ucl, color="red", linestyle="--", label="±3σ limits")
plt.axhline(lcl, color="red", linestyle="--")
plt.axvspan(0, 6, color="gray", alpha=0.15, label="baseline period")
plt.xlabel("Production day")
plt.ylabel("Mean Vπ (V)")
plt.title("Control chart: Vπ drift detection")
plt.legend()
plt.savefig("control_chart.png", dpi=150)
plt.show()