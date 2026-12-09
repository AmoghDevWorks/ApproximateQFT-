"""Approximate QFT with configurable small-angle rotation removal."""

from math import pi
from typing import Dict, List, Tuple

from qiskit import QuantumCircuit


APPROXIMATION_LEVELS: Dict[int, float] = {
    0: 0.0,
    1: pi / 32,
    2: pi / 16,
    3: pi / 8,
    4: pi / 4,
    5: pi / 2,
}


def controlled_rotation_count(num_qubits: int) -> int:
    return num_qubits * (num_qubits - 1) // 2


def approximate_qft(
    num_qubits: int,
    cutoff: float = 0.0,
    inverse: bool = False,
    do_swaps: bool = True,
) -> Tuple[QuantumCircuit, List[float], List[float]]:
    """Create approximate QFT/IQFT and return kept and removed angles."""
    if num_qubits < 1:
        raise ValueError("num_qubits must be at least 1")
    if cutoff < 0:
        raise ValueError("cutoff must be non-negative")

    qc = QuantumCircuit(num_qubits, name="ApproxIQFT" if inverse else "ApproxQFT")
    kept: List[float] = []
    removed: List[float] = []

    if inverse:
        if do_swaps:
            for i in range(num_qubits // 2):
                qc.swap(i, num_qubits - 1 - i)
        for target in range(num_qubits):
            for control in reversed(range(target)):
                separation = target - control
                angle = -pi / (2**separation)
                if abs(angle) > cutoff:
                    qc.cp(angle, control, target)
                    kept.append(angle)
                else:
                    removed.append(angle)
            qc.h(target)
    else:
        for target in reversed(range(num_qubits)):
            qc.h(target)
            for control in range(target):
                separation = target - control
                angle = pi / (2**separation)
                if abs(angle) > cutoff:
                    qc.cp(angle, control, target)
                    kept.append(angle)
                else:
                    removed.append(angle)
        if do_swaps:
            for i in range(num_qubits // 2):
                qc.swap(i, num_qubits - 1 - i)
    return qc, kept, removed


def cutoff_for_level(level: int) -> float:
    if level not in APPROXIMATION_LEVELS:
        raise ValueError(f"Approximation level must be 0-5, got {level}")
    return APPROXIMATION_LEVELS[level]
