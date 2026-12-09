"""Configurable Aer noise models."""

from dataclasses import dataclass
from typing import Dict

from qiskit_aer.noise import (
    NoiseModel,
    depolarizing_error,
    ReadoutError,
)


@dataclass(frozen=True)
class NoiseConfig:
    name: str
    single_qubit_error: float
    two_qubit_error: float
    measurement_error: float


NOISE_CONFIGS: Dict[str, NoiseConfig] = {
    "ideal": NoiseConfig("ideal", 0.0, 0.0, 0.0),
    "low": NoiseConfig("low", 0.0005, 0.005, 0.01),
    "medium": NoiseConfig("medium", 0.001, 0.01, 0.02),
    "high": NoiseConfig("high", 0.003, 0.03, 0.05),
}


def build_noise_model(config: NoiseConfig) -> NoiseModel:
    """Build one- and two-qubit gate plus measurement-readout noise."""
    if config.name == "ideal":
        return NoiseModel()

    model = NoiseModel()
    single = depolarizing_error(config.single_qubit_error, 1)
    two = depolarizing_error(config.two_qubit_error, 2)
    readout = ReadoutError([
        [1 - config.measurement_error, config.measurement_error],
        [config.measurement_error, 1 - config.measurement_error],
    ])

    model.add_all_qubit_quantum_error(single, ["h", "x", "p", "u1", "u2", "u3", "rx", "ry", "rz", "z"])
    model.add_all_qubit_quantum_error(two, ["cx", "cz", "swap", "cp"])
    model.add_all_qubit_readout_error(readout, ["measure"])
    return model
