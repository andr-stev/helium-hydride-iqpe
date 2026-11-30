
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from commuting_terms import GET_COMMUTING_GROUPS
from create_trotterized_circuits import CREATE_PAULI_STRING_GATE
from hamiltonian import HeH_HAMILTONIAN

import numpy as np

def CREATE_U_GATE():

    my_hamil = HeH_HAMILTONIAN()
    # print(my_hamil, "\n")

    commuting_hamil = my_hamil.group_commuting()

    num_qubits = my_hamil.num_qubits

    system = QuantumRegister(num_qubits, name="q")

    circuit = QuantumCircuit(system)

    for i in range(len(commuting_hamil)):

        commuting_group = commuting_hamil[i]
        # print(commuting_group, "\n")

        # print(len(my_hamil))
        for j in range(len(commuting_group)):

            my_pauli_string = commuting_group[j].paulis
            my_coefficient = np.real(commuting_group[j].coeffs)

            trotterized_gate = CREATE_PAULI_STRING_GATE(my_pauli_string[0], my_coefficient[0])

            circuit = circuit.compose(trotterized_gate, circuit.qubits)

    # print(circuit.draw("text"))

    return circuit.to_gate()


CREATE_U_GATE()
