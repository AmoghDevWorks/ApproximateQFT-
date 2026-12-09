"""Experiment grid runner used by the Streamlit dashboard."""

import os
from typing import Iterable, List

import pandas as pd

from .approximate_qft import approximate_qft, cutoff_for_level
from .circuit_metrics import circuit_metrics
from .evaluation import gate_reduction_percent, plot_results, save_results, success_probability
from .noise_models import NOISE_CONFIGS, build_noise_model
from .phase_estimation import build_qpe
from .simulation import circular_phase_error, run_aer

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")


def run_experiment_grid(
    counting_qubits: Iterable[int] = (3, 4, 5, 6, 7),
    levels: Iterable[int] = (0, 1, 2, 3, 4, 5),
    noises: Iterable[str] = ("ideal", "low", "medium", "high"),
    shots: int = 4096,
    phi: float = 0.375,
    tolerance: float = 1 / 16,
    seed: int = 12345,
) -> pd.DataFrame:
    """Run exact and approximate QPE simulations across the selected parameter grid."""
    os.makedirs(os.path.join(RESULTS_DIR, "plots"), exist_ok=True)
    os.makedirs(os.path.join(RESULTS_DIR, "tables"), exist_ok=True)

    exact_cache = {}
    for n in counting_qubits:
        exact_circuit = build_qpe(n, phi, approximation_level=0)
        exact_cache[n] = sum(exact_circuit.count_ops().values())

    rows: List[dict] = []
    for n in counting_qubits:
        original_rotations = n * (n - 1) // 2
        for level in levels:
            cutoff = cutoff_for_level(level)
            circuit = build_qpe(
                n,
                phi,
                approximation_level=level,
                cutoff=cutoff,
            )
            _, _, removed = approximate_qft(n, cutoff=cutoff, inverse=True)
            controlled_count = original_rotations - len(removed)
            metrics = circuit_metrics(circuit)

            for noise_name in noises:
                noise_config = NOISE_CONFIGS[noise_name]
                noise_model = build_noise_model(noise_config)
                counts, elapsed = run_aer(
                    circuit,
                    shots=shots,
                    noise_model=noise_model,
                    seed=seed,
                )
                probability, estimate = success_probability(counts, n, phi, tolerance)
                error = circular_phase_error(estimate, phi)
                rows.append({
                    "num_qubits": n,
                    "approximation_level": level,
                    "cutoff": cutoff,
                    "removed_controlled_rotations": len(removed),
                    "original_controlled_rotation_count": original_rotations,
                    "controlled_rotation_count": controlled_count,
                    "total_gate_count": metrics["total_gate_count"],
                    "two_qubit_gate_count": metrics["two_qubit_gate_count"],
                    "depth": metrics["depth"],
                    "estimated_phase": estimate,
                    "expected_phase": phi,
                    "absolute_phase_error": error,
                    "success_probability": probability,
                    "success_tolerance": tolerance,
                    "noise": noise_name,
                    "shots": shots,
                    "simulation_seconds": elapsed,
                    "gate_reduction_percent": gate_reduction_percent(
                        exact_cache[n], metrics["total_gate_count"]
                    ),
                })

    csv_path = os.path.join(RESULTS_DIR, "experiment_results.csv")
    frame = save_results(rows, csv_path)
    plot_results(frame, os.path.join(RESULTS_DIR, "plots"))
    return frame
