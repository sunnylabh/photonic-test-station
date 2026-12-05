"""Test station: run the full test on chips and decide pass/fail."""
import numpy as np

from instruments import FakeChip, FakeVoltageSource, FakePowerMeter
from routine import measure_sweep
from analysis import fit_vpi

SPEC = {
    "v_pi_min": 3.6,
    "v_pi_max": 4.4,
    "max_rms": 2e-5,
}
SOFTWARE_VERSION = "0.1.0"


def test_chip(chip, fail_rate=0.0, rng=None):
    """Run the full test on one chip. Returns a dict describing the result."""
    psu = FakeVoltageSource()
    pm = FakePowerMeter(psu, chip, fail_rate=fail_rate, rng=rng)

    record = {"chip_id": chip.chip_id, "software_version": SOFTWARE_VERSION}

    try:
        v, p = measure_sweep(psu, pm, np.linspace(0, 10, 101), n_avg=16)
        fit = fit_vpi(v, p)
    except Exception as err:
        record.update(result="ERROR", reason=str(err), v_pi=None)
        return record

    record.update(v_pi=fit["v_pi"], v_pi_err=fit["v_pi_err"],
                  rms=fit["rms_residual"])

    if not (SPEC["v_pi_min"] <= fit["v_pi"] <= SPEC["v_pi_max"]):
        record.update(result="FAIL", reason="v_pi out of spec")
    elif fit["rms_residual"] > SPEC["max_rms"]:
        record.update(result="FAIL", reason="poor fit")
    else:
        record.update(result="PASS", reason="")
    return record


def run_batch(n_wafers=3, chips_per_wafer=20, fail_rate=0.0005, seed=42):
    """Test every chip on several wafers and return a list of results."""
    rng = np.random.default_rng(seed)
    results = []
    for w in range(1, n_wafers + 1):
        for c in range(1, chips_per_wafer + 1):
            chip = FakeChip(f"W{w:02d}-C{c:02d}", rng=rng)
            record = test_chip(chip, fail_rate=fail_rate, rng=rng)
            record["wafer"] = f"W{w:02d}"
            results.append(record)
            print(f"{record['chip_id']}: {record['result']:5s} {record['reason']}")
    return results