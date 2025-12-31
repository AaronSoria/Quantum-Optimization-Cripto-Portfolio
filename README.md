# Quantum Optimization of a Cryptocurrency Portfolio

This repository contains an exploratory implementation of a **quantum-inspired portfolio optimization model** for cryptocurrencies, based on an **Ising Hamiltonian formulation** and solved using **variational quantum algorithms (QAOA)**.

The project accompanies an IEEE-style paper and is intended as a **reproducible benchmark and educational experiment**, rather than a claim of practical quantum advantage.

---

## Overview

The portfolio selection problem is formulated as a **combinatorial optimization task**:

- binary asset selection (include / exclude),
- trade-off between expected return and risk,
- fixed portfolio size constraint.

The model is mapped to a **QUBO / Ising Hamiltonian** and solved using a **hybrid quantum–classical workflow**, simulated on classical hardware.

---

## Problem Formulation

Given a set of cryptocurrencies, the objective is to:

- maximize expected return,
- minimize pairwise risk interactions,
- select exactly `k` assets.

This leads to a cost function of the form:

\[
C(x) = -\sum_i r_i x_i
+ \lambda \sum_{i,j} \Sigma_{ij} x_i x_j
+ A (\sum_i x_i - k)^2
\]

which is mapped to an Ising Hamiltonian using:

\[
x_i = \frac{1 - Z_i}{2}
\]

---

## Quantum Approach

- Each asset is encoded as a qubit.
- The cost function becomes a diagonal Ising Hamiltonian.
- The ground state is approximated using **QAOA**.
- Parameters are optimized classically (COBYLA).
- Final solutions are extracted via **post-selection**.

All quantum circuits are executed using **Qiskit Aer** in a local simulation environment.

---

## Results

- QAOA produces a broad distribution over candidate portfolios.
- Hard constraints (exact cardinality) are not perfectly enforced at low depth.
- Valid low-energy portfolios are nevertheless observed with non-negligible probability.
- Classical post-selection recovers the optimal feasible solution.

This behavior is consistent with known limitations of low-depth QAOA in constrained optimization.

---

## Disclaimer

⚠️ **Important**

This project is **not intended to be an exhaustive scientific investigation** nor a demonstration of quantum advantage in finance.

It is best understood as:
- a technical hobby,
- an educational experiment,
- and a reproducible benchmark shared with the community.

The goal is to explore modeling choices, mappings to quantum Hamiltonians, and practical limitations of current quantum algorithms.

---

## Future Work

Possible extensions include:
- constraint-preserving QAOA ansatz,
- warm-start strategies,
- noise-aware simulations,
- hybrid classical–quantum **trading bots** where quantum optimization assists portfolio rebalancing or risk allocation.

Such systems would require rigorous financial validation and are left as future exploration.

---

## Repository Structure

