"""Experiment aggregation, metrics, and plotting."""

import os
from typing import Iterable, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from qiskit.quantum_info import Statevector

from .simulation import circular_phase_error


def success_probability(
    counts: dict,
    counting_qubits: int,
    expected_phase: float,
    tolerance: float,
) -> tuple[float, float]:
    """Return probability within tolerance and the most probable estimate."""
    denominator = sum(counts.values())
    estimate = 0.0
    success = 0.0
    max_count = -1
    for bitstring, count in counts.items():
        estimate_candidate = int(bitstring, 2) / (2 ** counting_qubits)
        if count > max_count:
            max_count = count
            estimate = estimate_candidate
        if circular_phase_error(estimate_candidate, expected_phase) <= tolerance:
            success += count
    return success / denominator, estimate


def gate_reduction_percent(exact_count: float, approximate_count: float) -> float:
    if exact_count == 0:
        return 0.0
    return 100.0 * (exact_count - approximate_count) / exact_count


def state_fidelity(state_a: Statevector, state_b: Statevector) -> float:
    """Fidelity for pure states, distinct from phase-estimation success probability."""
    value = abs(state_a.inner(state_b)) ** 2
    return float(np.clip(value.real, 0.0, 1.0))


def save_results(results: Iterable[dict], csv_path: str) -> pd.DataFrame:
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    frame = pd.DataFrame(results)
    frame.to_csv(csv_path, index=False)
    return frame


def plot_results(frame: pd.DataFrame, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid")

    def save(name: str) -> None:
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, name), dpi=180, bbox_inches="tight")
        plt.close()

    if frame.empty:
        return

    plt.figure(figsize=(8, 5))
    sns.lineplot(data=frame, x="cutoff", y="depth", hue="num_qubits", marker="o")
    plt.xlabel("Approximation cutoff (radians)")
    plt.ylabel("Circuit depth")
    plt.title("Approximation Cutoff vs Circuit Depth")
    save("cutoff_vs_depth.png")

    plt.figure(figsize=(8, 5))
    sns.lineplot(data=frame, x="cutoff", y="removed_controlled_rotations", marker="o", errorbar=None)
    plt.xlabel("Approximation cutoff (radians)")
    plt.ylabel("Removed controlled rotations")
    plt.title("Cutoff vs Removed Controlled Rotations")
    save("cutoff_vs_removed_rotations.png")

    plt.figure(figsize=(8, 5))
    sns.lineplot(data=frame, x="cutoff", y="absolute_phase_error", hue="noise", marker="o")
    plt.xlabel("Approximation cutoff (radians)")
    plt.ylabel("Circular phase error")
    plt.title("Approximation vs Phase Estimation Error")
    save("cutoff_vs_phase_error.png")

    plt.figure(figsize=(8, 5))
    sns.lineplot(data=frame, x="noise", y="absolute_phase_error", hue="approximation_level", marker="o")
    plt.xlabel("Noise configuration")
    plt.ylabel("Circular phase error")
    plt.title("Noise Level vs Phase Estimation Accuracy")
    save("noise_vs_accuracy.png")

    exact = frame[frame["approximation_level"] == 0]
    approx = frame[frame["approximation_level"] > 0]
    plt.figure(figsize=(8, 5))
    if not exact.empty:
        sns.lineplot(data=exact, x="num_qubits", y="depth", label="Exact QFT", marker="o")
    if not approx.empty:
        sns.lineplot(data=approx, x="num_qubits", y="depth", label="Approximate QFT", marker="o")
    plt.xlabel("Counting qubits")
    plt.ylabel("Circuit depth")
    plt.title("Circuit Depth: Exact vs Approximate QFT")
    save("depth_exact_vs_approximate.png")

    plt.figure(figsize=(8, 5))
    sns.lineplot(data=frame, x="approximation_level", y="success_probability", hue="noise", marker="o")
    plt.xlabel("Approximation level")
    plt.ylabel("Success probability")
    plt.ylim(0, 1)
    plt.title("Success Probability Across Approximation Levels")
    save("success_probability.png")

    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=frame,
        x="gate_reduction_percent",
        y="absolute_phase_error",
        hue="noise",
        style="approximation_level",
    )
    plt.xlabel("Gate reduction (%)")
    plt.ylabel("Absolute accuracy loss")
    plt.title("Gate Reduction vs Accuracy Loss")
    save("gate_reduction_vs_accuracy_loss.png")

    pivot = frame.pivot_table(
        index="approximation_level",
        columns="noise",
        values="absolute_phase_error",
        aggfunc="mean",
    )
    if not pivot.empty:
        plt.figure(figsize=(8, 5))
        sns.heatmap(pivot, annot=True, fmt=".3f", cmap="magma_r")
        plt.xlabel("Noise configuration")
        plt.ylabel("Approximation level")
        plt.title("Phase Error: Approximation Level and Noise")
        save("phase_error_heatmap.png")
