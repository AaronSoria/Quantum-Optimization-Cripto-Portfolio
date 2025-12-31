import numpy as np
from scipy.optimize import minimize

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# -----------------------------
# 1) Problema: Hamiltoniano Ising H = c0 I + sum h_i Z_i + sum J_ij Z_i Z_j
# -----------------------------

assets = ["BTC","ETH","SOL","BNB","XRP","PAXG","ADA"]
n = len(assets)

c0 = 26.5856

h = np.array([
    -6.9450,  # BTC  Z0
    -6.7720,  # ETH  Z1
    -6.5742,  # SOL  Z2
    -6.4141,  # BNB  Z3
    -6.2441,  # XRP  Z4
    -5.1650,  # PAXG Z5
    -6.5261,  # ADA  Z6
], dtype=float)

J = {
    (0,1): 5.4250, (0,2): 5.3250, (0,3): 5.2750,
    (0,4): 5.2000, (0,5): 4.9250, (0,6): 5.3000,

    (1,2): 5.2762, (1,3): 5.2337, (1,4): 5.1700,
    (1,5): 4.9363, (1,6): 5.2550,

    (2,3): 5.1787, (2,4): 5.1300,
    (2,5): 4.9512, (2,6): 5.1950,

    (3,4): 5.1100, (3,5): 4.9587, (3,6): 5.1650,

    (4,5): 4.9700, (4,6): 5.1200,
    (5,6): 4.9550,
}

# -----------------------------
# 2) Utilidades: energía de un bitstring
# -----------------------------

def bitstring_to_z(bitstring: str) -> np.ndarray:
    """
    Qiskit counts usa strings donde el qubit 0 es el bit más a la derecha.
    bitstring[-1] corresponde a qubit 0.
    Z|0> = +1, Z|1> = -1  => z = 1 si bit=0, z = -1 si bit=1
    """
    z = np.zeros(n, dtype=int)
    for i in range(n):
        b = int(bitstring[-1 - i])   # qubit i
        z[i] = 1 if b == 0 else -1
    return z

def energy_of_bitstring(bitstring: str) -> float:
    z = bitstring_to_z(bitstring)
    e = c0 + float(np.dot(h, z))
    for (i, j), val in J.items():
        e += val * z[i] * z[j]
    return e

def expected_energy_from_counts(counts: dict) -> float:
    shots = sum(counts.values())
    exp_e = 0.0
    for bitstring, c in counts.items():
        p = c / shots
        exp_e += p * energy_of_bitstring(bitstring)
    return exp_e

# -----------------------------
# 3) Construcción QAOA 
# -----------------------------

def build_qaoa_circuit(gammas, betas) -> QuantumCircuit:
    """
    U = [UM(beta_p) UC(gamma_p)] ... [UM(beta_1) UC(gamma_1)] |+>^n
    UC(gamma) = exp(-i gamma H) con H diagonal en Z
      - Para h_i Z_i: exp(-i gamma h_i Z) = RZ(2*gamma*h_i)
      - Para J_ij Z_i Z_j: exp(-i gamma J Z Z) = RZZ(2*gamma*J)
    UM(beta) = prod_i exp(-i beta X_i) = RX(2*beta) en cada qubit
    """
    p = len(gammas)
    qc = QuantumCircuit(n, n)

    # Estado inicial |+>^n
    qc.h(range(n))

    for layer in range(p):
        gamma = gammas[layer]
        beta = betas[layer]

        # Cost unitary UC(gamma)
        for i in range(n):
            qc.rz(2.0 * gamma * h[i], i)
        for (i, j), val in J.items():
            qc.rzz(2.0 * gamma * val, i, j)

        # Mixer UM(beta)
        for i in range(n):
            qc.rx(2.0 * beta, i)

    qc.measure(range(n), range(n))
    return qc

# -----------------------------
# 4) Ejecución en Aer + optimización clásica
# -----------------------------

backend = AerSimulator()
shots = 3000
p_layers = 2

def run_counts(params):
    gammas = params[:p_layers]
    betas = params[p_layers:]
    qc = build_qaoa_circuit(gammas, betas)
    tqc = transpile(qc, backend, optimization_level=1)
    job = backend.run(tqc, shots=shots, seed_simulator=42)
    return job.result().get_counts()

def objective(params):
    # objetivo: minimizar energía esperada
    counts = run_counts(params)
    return expected_energy_from_counts(counts)

# Inicialización (valores razonables)
x0 = np.array([0.2, 0.7, 0.4, 0.9], dtype=float)  # [gamma1,gamma2,beta1,beta2]

res = minimize(
    objective,
    x0,
    method="COBYLA",
    options={"maxiter": 80, "rhobeg": 0.5}
)

print("Optimización terminada")
print("E_min (esperada):", res.fun)
print("params:", res.x)

# Ejecutar una vez más con los mejores parámetros para ver la distribución
best_counts = run_counts(res.x)

# Ordenar bitstrings por frecuencia
sorted_counts = sorted(best_counts.items(), key=lambda kv: kv[1], reverse=True)

def decode_portfolio(bitstring: str):
    # bitstring[-1-i] es qubit i
    picked = []
    for i, name in enumerate(assets):
        b = int(bitstring[-1 - i])
        if b == 1:
            picked.append(name)
    return picked

print("\nTop 10 carteras (bitstring -> activos | frecuencia | energía):")
for bitstring, c in sorted_counts[:10]:
    picked = decode_portfolio(bitstring)
    e = energy_of_bitstring(bitstring)
    print(bitstring, "->", picked, "|", c, "| E=", round(e, 4))
