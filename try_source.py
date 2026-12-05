from instruments import FakeVoltageSource

psu = FakeVoltageSource()

print("Who are you?", psu.query("*IDN?"))

psu.write("*RST")
psu.write("VOLT 2.5")
print("Set voltage:", psu.query("VOLT?"))
print("Output on?:", psu.query("OUTP?"))
print("Chip sees:", psu.applied_voltage(), "V")



psu.write("OUTP ON")
print("Output on?", psu.query("OUTP?"))
print("Chip sees:", psu.applied_voltage(), "V")


psu.write("OUTP OFF")
psu.write("VOLTAGE 3")
