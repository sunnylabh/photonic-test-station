import numpy as np
import matplotlib.pyplot as plt

from instruments import FakeChip, FakeVoltageSource, FakePowerMeter
from routine import measure_sweep
from analysis import mzi_model, fit_vpi

chip = FakeChip("W01-C01")
psu = FakeVoltageSource()
pm = FakePowerMeter(psu, chip)

v, p = measure_sweep(psu, pm, np.linspace(0, 10, 101), n_avg=16)
result = fit_vpi(v, p)

print(f"Fitted Vπ : {result['v_pi']:.4f} ± {result['v_pi_err']:.4f} V")
print(f"Secret Vπ : {chip.v_pi:.4f} V")
print(f"Fitted φ  : {result['phi']:.4f}   (secret {chip.phi:.4f})")
print(f"Fit RMS   : {result['rms_residual']:.2e} W")

v_fine = np.linspace(0, 10, 500)
plt.plot(v, p * 1e3, ".", label="measured")
plt.plot(v_fine, mzi_model(v_fine, result["p0"], result["v_pi"], result["phi"]) * 1e3,
         "-", label=f"fit: Vπ = {result['v_pi']:.3f} V")
plt.xlabel("Voltage (V)")
plt.ylabel("Optical power (mW)")
plt.title(f"MZI fit, chip {chip.chip_id}")
plt.legend()
plt.savefig("fit.png", dpi=150)
plt.show()