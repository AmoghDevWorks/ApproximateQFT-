"""Exact Quantum Fourier Transform implementation."""

from math import pi
from qiskit import QuantumCircuit


def qft(num_qubits: int, inverse: bool = False, do_swaps: bool = True) -> QuantumCircuit:
    """Create an n-qubit QFT or inverse-QFT circuit."""
    if num_qubits < 1:
        raise ValueError("num_qubits must be at least 1")

    qc = QuantumCircuit(num_qubits, name="IQFT" if inverse else "QFT")
    qft_rotations(qc, num_qubits, inverse=inverse, do_swaps=True)
    return qc


def qft_rotations(
    circuit: QuantumCircuit,
    num_qubits: int,
    inverse: bool = False,
    do_swaps: bool = True,
) -> None:
    """Append QFT rotations to an existing circuit in-place."""
    if inverse:
        if do_swaps:
            for i in range(num_qubits // 2):
                circuit.swap(i, num_qubits - 1 - i)
        for target in range(num_qubits):
            for control in reversed(range(target)):
                separation = target - control
                circuit.cp(-pi / (2**separation), control, target)
            circuit.h(target)
    else:
        for target in reversed(range(num_qubits)):
            circuit.h(target)
            for control in range(target):
                separation = target - control
                circuit.cp(pi / (2**separation), control, target)
        if do_swaps:
            for i in range(num_qubits // 2):
                circuit.swap(i, num_qubits - 1 - i)

