import os
import sys

from qiskit.quantum_info import Operator

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.approximate_qft import approximate_qft, controlled_rotation_count


def test_cutoff_zero_is_exact() -> None:
    exact, exact_kept, exact_removed = approximate_qft(4, cutoff=0.0)
    assert len(exact_kept) == controlled_rotation_count(4)
    assert exact_removed == []


def test_higher_cutoff_removes_more_rotations() -> None:
    removed_counts = []
    for cutoff in [0.0, 0.1, 0.2, 0.5, 1.0]:
        _, _, removed = approximate_qft(5, cutoff=cutoff)
        removed_counts.append(len(removed))
    assert removed_counts == sorted(removed_counts)


def test_large_cutoff_removes_all_controlled_rotations() -> None:
    _, _, removed = approximate_qft(5, cutoff=2.0)
    assert len(removed) == controlled_rotation_count(5)
