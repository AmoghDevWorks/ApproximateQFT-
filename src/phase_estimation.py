"""Quantum phase-estimation circuit construction."""

from typing import Tuple

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from .approximate_qft import approximate_qft
from .qft import qft


def build_qpe(
    counting_qubits: int,
    phi: float,
    approximation_level: int = 0,
    cutoff: float = 0.0,
    measure: bool = True,
) -> QuantumCircuit:
    """Build QPE for U=P(2*pi*phi), with eigenstate |1>."""
    if counting_qubits < 1:
        raise ValueError("counting_qubits must be at least 1")
    if not 0 <= phi < 1:
        raise ValueError("phi must be in [0, 1)")

    counting = QuantumRegister(counting_qubits, "count")
    target = QuantumRegister(1, "target")
    classical = ClassicalRegister(counting_qubits, "c") if measure else None
    circuit = QuantumCircuit(counting, target, classical) if classical else QuantumCircuit(counting, target)

    circuit.x(target[0])
    circuit.h(counting)
    for i in range(counting_qubits):
        power = 2 ** i
        circuit.cp(2 * 3.141592653589793 * phi * power, counting[i], target[0])

    if approximation_level == 0:
        iqft = qft(counting_qubits, inverse=True)
    else:
        iqft, _, _ = approximate_qft(counting_qubits, cutoff=cutoff, inverse=True)
    circuit.compose(iqft, qubits=list(range(counting_qubits)), inplace=True)
    if measure:
        circuit.measure(counting, classical)
    return circuit


def counts_to_estimate(counts: dict, counting_qubits: int) -> Tuple[float, float]:
    """Convert measured bit strings to the most probable estimate and success distribution."""
    if not counts:
        raise ValueError("counts cannot be empty")
    most_probable = max(counts, key=counts.get)
    estimate = int(most_probable, 2) / (2 ** counting_qubits)
    return estimate, float(max(counts.values()) / sum(counts.values()))
