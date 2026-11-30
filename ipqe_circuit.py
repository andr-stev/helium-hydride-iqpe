"""Iterative Quantum Phase Estimation (IPQE) circuit module for HeH+.

This module implements the Iterative Quantum Phase Estimation algorithm
to determine the eigenvalue of the helium hydride (HeH+) Hamiltonian.
The algorithm uses amplitude amplification to estimate the phase with
increasing precision in each iteration.
"""

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.library.generalized_gates import UnitaryGate
from qiskit.quantum_info import Operator
from qiskit_aer import AerSimulator

from create_u_gate import CREATE_U_GATE
from hamiltonian import HeH_HAMILTONIAN


def CREATE_IPQE_CIRCUIT(r: int, k: int, phi: str) -> str:
    """Construct and execute an Iterative Quantum Phase Estimation circuit.

    This function builds an IPQE circuit that estimates the eigenvalue of
    the HeH+ Hamiltonian using amplitude amplification. The circuit prepares
    an initial state, applies controlled time-evolution operators with
    increasing powers, measures the phase, and returns the most likely
    eigenvalue bitstring.

    Args:
        r: Total number of phase estimation iterations (precision).
            Determines the maximum power of the evolution operator.
        k: Starting iteration index for controlled operations.
            The algorithm uses powers 2^(k-1) through 2^(r-1).
        phi: Binary string representing the initial phase estimate.
            Used to compute the relative phase rotation angle for the
            amplitude amplification step.

    Returns:
        str: The most likely eigenvalue bitstring from measurement results.
            Returns a single-bit string ("0" or "1") based on measurement
            statistics.

    Circuit Structure:
        1. Initialize system in Hartree-Fock reference state
        2. Apply controlled-U^(2^(j-k)) gates with increasing powers
        3. Apply phase rotation based on input phi estimate
        4. Uncompute phase using Hadamard gates
        5. Measure ancilla qubit and apply majority voting

    Notes:
        - Hartree-Fock state is used as the reference eigenstate
        - The controlled-U gates are constructed by raising the base
          Trotterized evolution operator to appropriate powers
        - Measurement uses 1001 shots with majority voting for robustness
    """
    # Initialize classical and quantum simulator
    sim = AerSimulator()

    # Obtain the qubit Hamiltonian for HeH+ molecule
    my_hamil = HeH_HAMILTONIAN()

    # Determine number of system qubits from Hamiltonian
    hamil_qubits = my_hamil.num_qubits

    # Define quantum registers: 1 ancilla, n system qubits, 1 classical bit
    ancilla = QuantumRegister(1, name="ancilla")
    system_qubits = QuantumRegister(hamil_qubits, name="q")
    classical = ClassicalRegister(1)

    # Initialize combined circuit with ancilla, system, and classical registers
    circuit = QuantumCircuit(ancilla, system_qubits, classical)

    # Prepare initial Hartree-Fock reference state
    # Apply X gates to qubits 1 and 2 to create Slater determinant
    circuit.x(1)
    circuit.x(2)

    # Apply Hadamard to ancilla qubit for superposition
    circuit.h(0)

    # Obtain the Trotterized time-evolution gate for HeH+ Hamiltonian
    my_u_gate = CREATE_U_GATE()

    # Convert gate to matrix operator representation
    my_trotter_op = Operator(my_u_gate)

    # Raise operator to power 2^(k-1) for the first controlled gate
    # This implements the controlled-U^(2^(k-1)) operation
    trotter_op_to_power = my_trotter_op ** (2 ** (k - 1))

    # Create controlled unitary gate with label for phase estimation
    controlled_u_gate = UnitaryGate(trotter_op_to_power, label=f"U^{2**(k-1)}").control()
    # Compose controlled evolution gate into circuit on all qubits
    circuit = circuit.compose(controlled_u_gate, circuit.qubits)

    # Compute phase angle for amplitude amplification
    # Parse phi binary string to compute sum of fractional bits
    sum_value = 0
    digits_list = list(phi)
    j_values = list(range(k + 1, r + 1))

    for index, value in enumerate(digits_list):
        numerator = int(value)
        denominator = 2 ** (j_values[index] - k + 1)

        sum_value += numerator / denominator

    # Calculate Z_wk rotation angle for the Z_wk gate
    # This implements the controlled-phase rotation for amplitude amplification
    wk = (-2) * np.pi * sum_value

    # Apply phase rotation to ancilla qubit (Z_wk gate)
    circuit.p(wk, 0)

    circuit.h(0)

    # Measure ancilla qubit to extract phase information
    circuit.measure(0, 0)

    # Execute circuit
    counts = sim.run(transpile(circuit, sim), shots=1001).result().get_counts()

    # Determine and return most likely eigenvalue
    if len(counts) == 1:
        # All shots have same outcome; return directly
        result = list(counts.keys())
        return result[0]

    # Apply majority voting on measurement outcomes
    if counts["0"] > counts["1"]:
        return "0"
    elif counts["0"] < counts["1"]:
        return "1"

    # Ties will not happen with an odd number of shots
    # But probabilites should tilt to a single value either way
    else: return "Tie"
