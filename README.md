# Approximate QFT and Phase Estimation Under Noise

## Abstract
This project experimentally compares exact and approximate inverse Quantum Fourier Transforms inside Quantum Phase Estimation (QPE). It measures phase accuracy, success probability, circuit depth, gate counts, and the effect of configurable depolarizing, two-qubit, and readout noise.

## Problem and motivation
Small-angle controlled phase rotations are often expensive when transpiled to hardware-native gates. Approximate QFT removes these rotations to reduce circuit complexity. The central question is whether this simplification remains accurate as noise and system size increase.

## Architecture
```mermaid
flowchart LR
    A[app.py Streamlit Dashboard] --> R[experiment_runner.py]
    R --> B[phase_estimation.py]
    B --> C[exact qft.py or approximate_qft.py]
    B --> D[simulation.py]
    D --> E[noise_models.py]
    D --> F[evaluation.py]
    F --> G[results CSV and plots]
```

## Launch the Streamlit dashboard
Double-click **`launch_app.bat`** in the project folder to start the dashboard using the project's `.venv` environment (with user-site packages isolated so global/Anaconda NumPy conflicts do not occur).

If `.venv` has not been created yet:
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The dashboard provides live experiment controls for counting qubits, approximation levels, noise, phase, tolerance, shots, and seed. It displays accuracy, circuit complexity, gate-reduction trade-offs, heatmaps, a filterable data table, and CSV download.

Default sidebar settings evaluate 3--5 counting qubits, approximation levels 0--5, ideal/low/medium noise, 2048 shots, and phase `0.375` (with support for up to 7 qubits, high noise, and up to 8192 shots).

## Approximation levels
Level 0 is exact. Levels 1--5 use cutoffs `pi/32`, `pi/16`, `pi/8`, `pi/4`, and `pi/2` radians. A controlled phase rotation is removed only when `|angle| <= cutoff`. Number of removed gates is therefore reported separately from cutoff.

## Outputs
- `results/experiment_results.csv`
- `results/plots/*.png`
- `results/tables/`

Plots include cutoff versus depth, removed rotations, phase error, noise accuracy, exact-versus-approximate depth, success probability, gate reduction versus accuracy loss, and a phase-error heatmap.

## Metrics
- Circular phase error: `min(|e-p| mod 1, 1-|e-p| mod 1)`
- Success probability: fraction of all shots whose estimated phase is within the configured circular tolerance
- Gate reduction: `(exact total gates - approximate total gates) / exact total gates * 100`
- State fidelity: squared inner-product overlap for pure approximate-versus-exact QFT states

State fidelity is not the QPE success probability.

## Tests
```powershell
python -m pip install pytest
python -m pytest -q
```

## Limitations
The project uses noiseless Aer statevector checks and an Aer noise model. It does not claim to represent a particular physical processor. Approximation, compilation, and readout behavior vary with future Qiskit releases and hardware.

