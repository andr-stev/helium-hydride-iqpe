"""Quantum circuit module for creating Trotterized Hamiltonian gates.

This module provides utilities to construct quantum gates representing
Trotterized time evolution of the HeH+ Hamiltonian by composing
Pauli string exponentials.
"""

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Gate

from create_trotterized_circuits import CREATE_PAULI_STRING_GATE
from hamiltonian import HeH_HAMILTONIAN


def CREATE_U_GATE() -> Gate:
    """Construct a quantum gate representing Trotterized HeH+ Hamiltonian evolution.

    This function generates a parameterized quantum gate that implements
    the time-evolution operator for the helium hydride (HeH+) Hamiltonian
    using Trotter decomposition. The Hamiltonian is first grouped
    into commuting Pauli terms, and each term is exponentiated individually.

    Returns:
        Gate: A parameterized quantum gate representing the Trotterized
            time-evolution operator for the full HeH+ Hamiltonian. The gate
            can be applied to a quantum circuit for variational or
            quantum simulation algorithms.

    Notes:
        - The Hamiltonian is decomposed into commuting subgroups to minimize
          Trotter error. Each subgroup consists of mutually commuting Pauli
          operators that can be exponentiated simultaneously.
        - Individual Pauli string exponentials are composed sequentially
          to build the full time-evolution operator.
    """
    # Obtain the qubit Hamiltonian for HeH+ molecule
    my_hamil = HeH_HAMILTONIAN()

    # Group commuting Pauli operators for more efficient Trotterization
    # Commuting terms can be exponentiated simultaneously, reducing error
    commuting_hamil = my_hamil.group_commuting()

    number_of_qubits = my_hamil.num_qubits

    # Create quantum register with the required number of qubits
    system = QuantumRegister(number_of_qubits, name="q")

    # Initialize the base quantum circuit
    circuit = QuantumCircuit(system)

    # Compose Trotterized gates for each commuting subgroup
    for i in range(len(commuting_hamil)):
        commuting_group = commuting_hamil[i]

        # Apply individual Pauli string exponentials within each commuting group
        for j in range(len(commuting_group)):
            my_pauli_string = commuting_group[j].paulis
            my_coefficient = np.real(commuting_group[j].coeffs)

            # Create Trotterized gate for the current Pauli string
            trotterized_gate = CREATE_PAULI_STRING_GATE(str(my_pauli_string[0]), my_coefficient[0])
            assert trotterized_gate is not None
            assert circuit is not None

            # Compose the gate into the circuit on all qubits
            circuit = circuit.compose(trotterized_gate, circuit.qubits)

    assert circuit is not None
    return circuit.to_gate()
