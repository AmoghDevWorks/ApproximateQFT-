"""Circuit complexity metrics."""

from typing import Dict

from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager


def count_rotations(circuit: QuantumCircuit) -> int:
    return sum(1 for instruction in circuit.data if instruction.operation.name == "cp")


def circuit_metrics(circuit: QuantumCircuit) -> Dict[str, int]:
    counts = circuit.count_ops()
    two_qubit_gate_count = sum(
        count for name, count in counts.items()
        if next(
            (instruction.operation.num_qubits for instruction in circuit.data
             if instruction.operation.name == name),
            0,
        ) == 2
    )
    return {
        "total_gate_count": sum(counts.values()),
        "depth": circuit.depth(),
        "two_qubit_gate_count": two_qubit_gate_count,
    }


def transpile_for_aer(circuit: QuantumCircuit, optimization_level: int = 1) -> QuantumCircuit:
    pm = generate_preset_pass_manager(
        optimization_level=optimization_level,
        basis_gates=["p", "u1", "u2", "u3", "cx", "x", "h", "z", "cz", "rx", "ry", "rz", "swap", "measure", "reset"],
    )
    return pm.run(circuit)
