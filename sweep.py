import numpy as np
import matplotlib.pyplot as plt

from instruments import FakeChip, FakeVoltageSource, FakePowerMeter
from routine import measure_sweep

chip = FakeChip("W01-C01")
psu = FakeVoltageSource()
pm = FakePowerMeter(psu, chip)

voltages = np.linspace(0, 10, 101)

v1, p1 = measure_sweep(psu, pm, voltages, n_avg=1)
v16, p16 = measure_sweep(psu, pm, voltages, n_avg=16)

print("Output still on after sweep?", psu.query("OUTP?"))

plt.plot(v1, p1 * 1e3, ".", alpha=0.5, label="1 reading per point")
plt.plot(v16, p16 * 1e3, "-", label="average of 16")
plt.axvline(chip.v_pi, color="gray", linestyle="--", label="secret Vπ")
plt.xlabel("Voltage (V)")
plt.ylabel("Optical power (mW)")
plt.title(f"Voltage sweep, chip {chip.chip_id}")
plt.legend()
plt.savefig("sweep.png", dpi=150)
plt.show()