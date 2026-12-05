"""Database: store every test result permanently in SQLite."""
import sqlite3
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS chips (
    chip_id TEXT PRIMARY KEY,
    wafer   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS test_runs (
    run_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    chip_id          TEXT NOT NULL REFERENCES chips(chip_id),
    tested_at        TEXT NOT NULL,
    station          TEXT NOT NULL,
    software_version TEXT NOT NULL,
    v_pi             REAL,
    v_pi_err         REAL,
    rms              REAL,
    result           TEXT NOT NULL,
    reason           TEXT
);
"""


def connect(path="results.db"):
    """Open (or create) the database file and make sure the tables exist."""
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def save_result(conn, record, station="STATION-1", tested_at=None):
    """Store one test result (the dict returned by test_chip)."""
    tested_at = tested_at or datetime.now().isoformat(timespec="seconds")
    conn.execute(
        "INSERT OR IGNORE INTO chips (chip_id, wafer) VALUES (?, ?)",
        (record["chip_id"], record["wafer"]),
    )
    conn.execute(
        """INSERT INTO test_runs
           (chip_id, tested_at, station, software_version,
            v_pi, v_pi_err, rms, result, reason)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (record["chip_id"], tested_at, station, record["software_version"],
         record.get("v_pi"), record.get("v_pi_err"), record.get("rms"),
         record["result"], record["reason"]),
    )
    conn.commit()