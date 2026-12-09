import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.phase_estimation import build_qpe, counts_to_estimate
from src.simulation import circular_phase_error, run_aer


def test_qpe_estimates_binary_exact_phase() -> None:
    counts, _ = run_aer(build_qpe(4, 0.375), shots=4096, seed=123)
    estimate, probability = counts_to_estimate(counts, 4)
    assert abs(circular_phase_error(estimate, 0.375)) < 0.01


def test_noisy_counts_are_valid() -> None:
    from src.noise_models import NOISE_CONFIGS, build_noise_model
    counts, _ = run_aer(
        build_qpe(3, 0.25),
        shots=512,
        noise_model=build_noise_model(NOISE_CONFIGS["medium"]),
        seed=7,
    )
    assert sum(counts.values()) == 512
    assert all(isinstance(key, str) for key in counts)
