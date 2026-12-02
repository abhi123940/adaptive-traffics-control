"""Synthetic data generator for the adaptive traffic signal project.

The "ground truth" green time is produced by a Webster-inspired proportional
split: the approach with more demand gets a larger share of the fixed cycle.
This is SYNTHETIC data. It demonstrates the pipeline; it is not a measurement
of a real junction. Replace it with real counts if your course provides them.
"""
import numpy as np
import pandas as pd

COLUMNS = [
    "record_id", "hour", "queue_ns", "queue_ew",
    "arrival_ns", "arrival_ew", "ped_call", "rain", "green_ns_s",
]
FEATURES = ["hour", "queue_ns", "queue_ew", "arrival_ns", "arrival_ew", "ped_call", "rain"]
TARGET = "green_ns_s"

MIN_GREEN = 10.0   # seconds, safety minimum
MAX_GREEN = 80.0   # seconds, safety maximum
SPLITTABLE = 60.0  # seconds shared between the two approaches


def optimal_green(queue_ns, queue_ew, arrival_ns, arrival_ew, ped_call, rain,
                  noise=None):
    """Return the NS green time (seconds) for the given traffic state."""
    d_ns = queue_ns + 2.0 * arrival_ns
    d_ew = queue_ew + 2.0 * arrival_ew
    share = d_ns / (d_ns + d_ew + 1e-6)
    green = MIN_GREEN + SPLITTABLE * share
    green = green + 5.0 * ped_call + 6.0 * rain * (share - 0.5)
    if noise is not None:
        green = green + noise
    return np.clip(green, MIN_GREEN, MAX_GREEN)


def _hour_factor(hour):
    if 7 <= hour <= 10 or 16 <= hour <= 19:
        return 1.6
    if hour <= 5:
        return 0.4
    return 1.0


def generate(n=3000, seed=42, id_prefix="TRF"):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        hour = int(rng.integers(0, 24))
        f = _hour_factor(hour)
        bias = rng.uniform(0.5, 1.5)  # which direction is busier this time
        arr_ns = float(np.clip(rng.normal(10 * f * bias, 3), 0.5, 30))
        arr_ew = float(np.clip(rng.normal(10 * f * (2 - bias), 3), 0.5, 30))
        q_ns = int(np.clip(rng.poisson(arr_ns * 1.2 + rng.integers(0, 8)), 0, 60))
        q_ew = int(np.clip(rng.poisson(arr_ew * 1.2 + rng.integers(0, 8)), 0, 60))
        ped = int(rng.random() < 0.25)
        rain = int(rng.random() < 0.2)
        g = float(optimal_green(q_ns, q_ew, arr_ns, arr_ew, ped, rain,
                                noise=rng.normal(0, 1.5)))
        rows.append([f"{id_prefix}-{i + 1:03d}", hour, q_ns, q_ew,
                     round(arr_ns, 1), round(arr_ew, 1), ped, rain, round(g, 1)])
    return pd.DataFrame(rows, columns=COLUMNS)


if __name__ == "__main__":
    print(generate(5).to_string(index=False))
