# Methodology

## 1. Research workflow
Each run constructs QPE with a phase gate `P(2*pi*phi)` on a target eigenstate `|1>`. The counting register receives Hadamards and controlled powers of the phase gate. The counting register is then transformed with exact or approximate inverse QFT and measured. Counts are converted to a normalized phase and compared with the known `phi`.

Experimental placeholders should be replaced by values from `results/experiment_results.csv`; this document intentionally contains no fabricated results.

## 2. QFT mathematics
The n-qubit QFT maps a basis state `|j>` to

`|F(j)> = 1/sqrt(2^n) sum_y exp(2*pi*i*j*y/2^n)|y>`.

The circuit applies a Hadamard followed by controlled rotations of angle

`theta_k = pi / 2^(k-1)`,

where `k` measures separation between the target and control, then reverses output qubit order with swaps.

For example, with three qubits, rotations include `pi/2`, `pi/4`, and `pi/2`.

## 3. Approximate QFT
The approximate circuit uses the same Hadamards and swaps but omits a controlled phase if `|theta| <= cutoff`. Level 1--5 cutoffs are `pi/32`, `pi/16`, `pi/8`, `pi/4`, and `pi/2`. Level 0 is exact.

Removing a rotation replaces the rotation by identity. The approximation error grows as more small-angle couplings are omitted. The implementation separately records:

- threshold/cutoff
- number removed
- original controlled-rotation count
- retained controlled-rotation count

## 4. QPE
For unitary `U` and eigenstate `|u>`, controlled `U^(2^j)` introduces phase `exp(2*pi*i*2^j*phi)`. After the inverse QFT, measuring the counting register gives a binary approximation of `phi`.

For n counting qubits and bit value `b`, the estimate is:

`phi_estimate = b / 2^n`.

Here `U=P(2*pi*phi)`, `U|1>=exp(2*pi*i*phi)|1>`. Controlled powers use angles `2*pi*phi*2^j`.

## 5. Noise
The ideal model adds no errors. Low, medium, and high configurations add progressively larger one-qubit depolarizing errors, two-qubit depolarizing errors, and symmetric measurement readout errors. Aer applies them to gate and measurement instructions. These are illustrative model parameters, not a physical-device characterization.

## 6. Metrics
**Circular phase error**

`d=|(e-p) mod 1|`
`error=min(d,1-d)`

This avoids treating values near 0 and 1 as far apart.

**Success probability**

For counts `C_b`, `P_success=sum(C_b for d(b/2^n,p)<=tolerance)/sum(C_b)`.

The default tolerance is `1/16`, or `1/16` of one phase cycle. It is an experiment-wide success definition.

**Circuit depth**

The number of sequential instruction layers after the circuit is constructed. Compilation may change this value.

**Gate reduction**

`100*(G_exact-G_approx)/G_exact`.

**Fidelity**

For pure states `|a>` and `|b>`, fidelity is `|<a|b>|^2`. It evaluates QFT output fidelity and is independent of QPE success probability.

## 7. Experiment procedure
1. Construct exact and approximate QPE circuits.
2. Apply transpilation and the selected noise model.
3. Run Aer with a fixed seed and configured shots.
4. Decode counts and calculate circular error and success probability.
5. Save all rows to `results/experiment_results.csv`.
6. Generate plots from the actual completed rows.

## 8. Interpretation and limitations
Approximation may reduce gates and depth but can introduce phase-dependent bias or broaden the measured distribution. Noise can make simplification beneficial in some operating regions and harmful in others. Finite shots, fixed integer resolution, and random seeds cause statistical variation. Statevector fidelity does not by itself predict noisy QPE success.
