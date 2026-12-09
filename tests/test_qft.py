import os
import sys

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.qft import qft


def test_fourier_transform_basis_state_one() -> None:
    qc = qft(3, do_swaps=False)
    state = Statevector.from_int(1, 2 ** 3).evolve(qc)
    expected = np.ones(8, dtype=complex) / np.sqrt(8)
    expected *= np.exp(2j * np.pi * np.arange(8) * 1 / 8)
    assert np.allclose(state.data, expected)


def test_inverse_qft_reverses_qft() -> None:
    forward = qft(3, do_swaps=False)
    reverse = qft(3, inverse=True, do_swaps=False)
    qc = QuantumCircuit(3)
    qc.x(0)
    qc.compose(forward, inplace=True)
    qc.compose(reverse, inplace=True)
    state = Statevector.from_instruction(qc)
    assert np.allclose(state.data, Statevector.from_int(1, 8).data)
