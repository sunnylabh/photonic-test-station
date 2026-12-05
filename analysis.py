"""Analysis: turn raw sweep data into chip parameters."""
import numpy as np
from scipy.optimize import curve_fit


def mzi_model(v, p0, v_pi, phi):
    """Ideal MZI output: P(V) = P0 * cos²(π·V / (2·Vπ) + φ)."""
    return p0 * np.cos(np.pi * v / (2 * v_pi) + phi) ** 2


def fit_vpi(voltages, powers, v_pi_guess=4.0):
    """Fit the MZI model to a sweep. Returns a dict of results."""
    p0_guess = np.max(powers)
    guess = [p0_guess, v_pi_guess, 0.0]

    lower = [0.0, 1.0, -np.pi / 2]
    upper = [2 * p0_guess, 10.0, np.pi / 2]

    params, cov = curve_fit(mzi_model, voltages, powers,
                            p0=guess, bounds=(lower, upper))
    errors = np.sqrt(np.diag(cov))

    residuals = powers - mzi_model(voltages, *params)
    rms = np.sqrt(np.mean(residuals ** 2))

    return {
        "p0": params[0], "p0_err": errors[0],
        "v_pi": params[1], "v_pi_err": errors[1],
        "phi": params[2], "phi_err": errors[2],
        "rms_residual": rms,
    }