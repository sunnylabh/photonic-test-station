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