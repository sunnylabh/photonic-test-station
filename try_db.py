import sqlite3
import pandas as pd

from station import run_batch
from db import connect, save_result

conn = connect("results.db")

results = run_batch()
for record in results:
    save_result(conn, record)

print("\n--- Yield per wafer ---")
print(pd.read_sql("""
    SELECT c.wafer,
           COUNT(*)                                           AS tested,
           SUM(t.result = 'PASS')                             AS passed,
           ROUND(100.0 * SUM(t.result = 'PASS') / COUNT(*), 1) AS yield_pct
    FROM test_runs t
    JOIN chips c ON t.chip_id = c.chip_id
    GROUP BY c.wafer
    ORDER BY c.wafer
""", conn))

print("\n--- Failed chips ---")
print(pd.read_sql("""
    SELECT chip_id, ROUND(v_pi, 3) AS v_pi, reason
    FROM test_runs
    WHERE result != 'PASS'
""", conn))

conn.close()