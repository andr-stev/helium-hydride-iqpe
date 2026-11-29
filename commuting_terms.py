import numpy as np
from qiskit.quantum_info import Pauli

from hamiltonian import HeH_HAMILTONIAN


def COMMUTE_CHECK(pauli_one, pauli_two):
    """Check if two Pauli strings commute."""

    pauli_1 = list(pauli_one)
    pauli_2 = list(pauli_two)

    different = 0
    for i in range(len(pauli_1)):
        if (pauli_1[i] != pauli_2[i]) and (pauli_1[i] != "I") and (pauli_2[i] != "I"):
            different += 1

    return (different % 2) == 0


def GET_COMMUTING_GROUPS():
    my_hamil = HeH_HAMILTONIAN()
    paulis = my_hamil.paulis

    # Create list of (pauli_string, coefficient)
    term_list = [str(paulis[i]) for i in range(len(my_hamil))]

    term_list.remove("I"*len(term_list[0]))

    print(term_list, "\n")

    # Group commuting terms
    groups = []
    used = [False] * len(term_list)

    for i in range(len(term_list)):
        if used[i]:
            continue

        group = [term_list[i]]
        used[i] = True

        for j in range(i+1, len(term_list)):
            if not used[j]:
                # Check if term[j] commutes with ALL terms in current group

                commutes = all(COMMUTE_CHECK(term_list[j], group[k]) for k in range(len(group)))

                if commutes:
                    group.append(term_list[j])
                    used[j] = True

        if len(group) > 1:
            groups.append(group)

    return groups

# groupda= get_commuting_groups()
# for p in range(len(groupda)):
#     print(groupda[p])
#
# #Check communte
# #
# for i in range(len(groupda)):
#     for j in range(len(groupda[i])):
#         commuting = all(commute(groupda[i][j], groupda[i][k]) for k in range(len(groupda[i])))
#         print(commuting, i, j)
