"""Aer simulation helpers."""

import time
from typing import Dict, Optional, Tuple

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel


def run_aer(
    circuit: QuantumCircuit,
    shots: int = 4096,
    noise_model: Optional[NoiseModel] = None,
    seed: int = 12345,
    optimization_level: int = 1,
) -> Tuple[Dict[str, int], float]:
    """Run a circuit with Aer and return counts plus wall-clock seconds."""
    if shots < 1:
        raise ValueError("shots must be positive")
    backend = AerSimulator(method="automatic", noise_model=noise_model)
    transpiled = transpile(
        circuit,
        backend,
        basis_gates=["cx", "h", "x", "p", "u", "sx", "rz", "measure"],
        optimization_level=optimization_level,
    )
    start = time.perf_counter()
    result = backend.run(transpiled, shots=shots, seed_simulator=seed).result()
    elapsed = time.perf_counter() - start
    return result.get_counts(), elapsed


def circular_phase_error(estimated: float, expected: float) -> float:
    """Circular distance between phases in [0, 1)."""
    difference = abs(estimated - expected) % 1.0
    return min(difference, 1.0 - difference)
