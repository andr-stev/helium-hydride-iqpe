


import numpy as np

from ipqe_circuit import CREATE_IPQE_CIRCUIT


def IPQE_RESULTS(t):

    k_values = list(range(1,t+1))
    k_values.reverse()

    phi = ""
    for k in k_values:
        bit_result = CREATE_IPQE_CIRCUIT(t, k, phi)
        phi = bit_result + phi

    print("Binary Result:", phi)
    binary_fraction = "0." + phi
    print("Binary Fraction:", binary_fraction)


    binary_digits = list(phi)

    decimal_fraction = 0
    for i, val in enumerate(binary_digits):
        frac = int(val) / (2**(i+1))
        decimal_fraction += frac


    print("Phi:", decimal_fraction)
    print("E_0 = -2pi Phi =", -2*np.pi*decimal_fraction)


IPQE_RESULTS(8)
