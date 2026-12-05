import numpy as np

class FakeChip:
    def __init__(self, chip_id, rng=None):
        self.chip_id = chip_id
        self.rng = rng if rng is not None else np.random.default_rng()

        self.v_pi = self.rng.normal(loc=4.0, scale=0.2)
        self.p0= 1e-3
        self.phi = self.rng.uniform(-0.3, 0.3)
        self.noise_level = 0.01 * self.p0

    def output_power(self, voltage):
        ideal = self.p0 * np.cos(np.pi * voltage /(2 * self.v_pi) + self.phi) ** 2
        noise = self.rng.normal(0, self.noise_level)
        return ideal + noise 

class FakeVoltageSource:
    def __init__(self):
        self.voltage = 0.0
        self.output_on = False

    def write(self, command):
        command = command.strip().upper()

        if command == "*RST":
            self.voltage = 0.0
            self.output_on = False
        elif command.startswith("VOLT "):
            value = command.split()[1]
            self.voltage = float(value)
        elif command == "OUTP ON":
            self.output_on = True
        elif command == "OUTP OFF":
            self.output_on = False
        else:
            raise ValueError(f"Unknown command: {command}")
        
    def query(self, command):
        command = command.strip().upper()

        if command == "*IDN?":
            return "FakeCorp, VS-100, SN0001, 1.0"
        elif command == "VOLT?":
            return str(self.voltage)
        elif command == "OUTP?":
            return "1" if self.output_on else "0"
        else:
            raise ValueError(f"Unknown query: {command}")

    def applied_voltage(self):
        return self.voltage if self.output_on else 0.0

class FakePowerMeter:

    def __init__(self, source, chip, fail_rate=0.0, rng=None):
        self.source = source
        self.chip = chip
        self.fail_rate = fail_rate
        self.rng = rng if rng is not None else np.random.default_rng()

    def write(self, command):
        command = command.strip().upper()
        if command == "*RST":
            pass
        else:
            raise ValueError(f"Unknown command: {command}")

    def query(self, command):
        command = command.strip().upper()

        if command == "*IDN?":
            return "FakeCorp,PM-200,SN0042,1.0"
        elif command == "MEAS:POW?":
            if self.rng.random() < self.fail_rate:
                raise TimeoutError("Power meter did not respond")
            voltage = self.source.applied_voltage()
            power = self.chip.output_power(voltage)
            return f"{power:.6E}"
        else:
            raise ValueError(f"Unknown query: {command}")
