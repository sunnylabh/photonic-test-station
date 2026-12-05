# Photonic Test Station (simulated)

A learning project that simulates an automated production test for photonic chips.
Python controls (simulated) lab instruments with SCPI commands, sweeps each chip,
fits its transfer curve, decides pass/fail, stores every result in SQLite and
monitors the process with a control chart.

All instruments, chips and data are simulated. No real hardware or company data is used.

## Pipeline

```
FakeVoltageSource ──"VOLT 2.5"──▶ FakeChip (MZI) ──light──▶ FakePowerMeter
        ▲                                                       │
        │ SCPI write                                SCPI query  │ "6.18E-04"
        └──────────────── measure_sweep() ◀─────────────────────┘
                               │ voltages, powers
                               ▼
                         fit_vpi()  →  V_pi ± error, fit RMS
                               │
                               ▼
                 test_chip()  →  PASS / FAIL / ERROR (spec limits)
                               │
                               ▼
                   SQLite (chips, test_runs)  →  yield, failures, control chart
```

## What each part does

| File | Purpose |
|---|---|
| `instruments.py` | `FakeChip`: MZI with transfer function P(V) = P0·cos²(πV / 2Vπ + φ), per-chip variation and noise. `FakeVoltageSource` and `FakePowerMeter`: accept SCPI commands (`*IDN?`, `*RST`, `VOLT`, `OUTP ON/OFF`, `MEAS:POW?`); the meter can simulate timeouts. |
| `routine.py` | `measure_sweep()`: voltage sweep with averaging (noise ∝ 1/√N), output always switched off in `finally`. `query_with_retry()`: retries instrument timeouts. |
| `analysis.py` | `fit_vpi()`: least-squares fit of the MZI model (`scipy.optimize.curve_fit`) returning Vπ, P0, φ with 1σ uncertainties and the residual RMS. |
| `station.py` | `test_chip()`: full test of one chip against spec limits; any error is recorded as `ERROR` without stopping the batch. `run_batch()`: tests several wafers. Results carry the software version for traceability. |
| `db.py` | SQLite schema (`chips`, `test_runs`) and `save_result()`, using parameterised queries. |
| `try_*.py`, `sweep.py` | Step-by-step demo scripts. |

## Results

**Fit of one chip.** The fitted Vπ matched the simulated value to within its uncertainty
(e.g. 3.9594 ± 0.0010 V vs 3.9595 V), and the residual RMS (2.4 µW) equals the expected
averaged noise level (1% noise / √16), so the residuals are pure noise.

![MZI fit](fit.png)

**Batch test (3 wafers × 20 chips).** Spec limits 3.6–4.4 V (±2σ) give a yield of about 95%,
reported per wafer with SQL (`JOIN` + `GROUP BY`).

**Control chart.** Four weeks of production with a slow Vπ drift starting on day 14.
Control limits (±3σ) come from a 7-day baseline. The chart raised an alarm on day 18,
about a week before the failure rate rose sharply (45% of chips in the last 4 days
vs 7% in the first two weeks).

![Control chart](control_chart.png)

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python try_fit.py      # sweep and fit one chip
python try_db.py       # test 60 chips, store in results.db, print yield per wafer
python try_drift.py    # simulate 4 weeks with drift, plot the control chart
```

## Possible next steps

- Drive real instruments through PyVISA (or `pyvisa-sim`) instead of the fake classes
- Store raw sweep data per test run
- Unit tests with pytest and CI with GitHub Actions
- Additional control-chart rules (e.g. Western Electric rules)
