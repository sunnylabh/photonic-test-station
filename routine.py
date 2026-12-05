import time
import numpy as np


def query_with_retry(instrument, command, retries=3):
    """Ask an instrument something; try again if it times out."""
    for attempt in range(1, retries + 1):
        try:
            return instrument.query(command)
        except TimeoutError:
            if attempt == retries:
                raise


def measure_sweep(psu, pm, voltages, n_avg=8, settle_time=0.0):
    """Sweep the voltage and measure the optical power at each step.

    psu, pm      : voltage source and power meter (SCPI instruments)
    voltages     : list or array of voltages to apply
    n_avg        : readings to average per point (noise shrinks by sqrt(n_avg))
    settle_time  : seconds to wait after each voltage change
    Returns two numpy arrays: voltages, mean powers.
    """
    voltages = np.asarray(voltages, dtype=float)
    powers = np.zeros(len(voltages))

    psu.write("*RST")
    pm.write("*RST")

    try:
        psu.write("OUTP ON")
        for i, v in enumerate(voltages):
            psu.write(f"VOLT {v:.4f}")
            time.sleep(settle_time)

            readings = [float(query_with_retry(pm, "MEAS:POW?")) for _ in range(n_avg)]
            powers[i] = np.mean(readings)
    finally:
        psu.write("OUTP OFF")

    return voltages, powers