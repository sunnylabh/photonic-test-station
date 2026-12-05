from instruments import FakeChip, FakeVoltageSource, FakePowerMeter

chip = FakeChip("W01-C01")
psu = FakeVoltageSource()
pm = FakePowerMeter(psu, chip)

print(psu.query("*IDN?"))
print(pm.query("*IDN?"))

psu.write("*RST")
psu.write("OUTP ON")

for v in [0, 1, 2, 3, 4, 5, 6, 8]:
    psu.write(f"VOLT {v}")
    reply = pm.query("MEAS:POW?")
    power = float(reply)
    print(f"V = {v} V   reply = {reply}   as number = {power:.6f} W")

psu.write("OUTP OFF")
print("Secret v_pi:", round(chip.v_pi, 3), "V")
