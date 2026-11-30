"""Iterative Quantum Phase Estimation results module for HeH+.

This module implements the recursive phase estimation loop that builds
up the eigenvalue estimate bit by bit using amplitude amplification.
It orchestrates multiple IPQE circuit executions to construct the final
phase estimate with increasing precision.
"""

import numpy as np

from ipqe_circuit import CREATE_IPQE_CIRCUIT


def IPQE_RESULTS(r: int) -> None:
    """Execute recursive IPQE to estimate the HeH+ ground state eigenvalue.

    This function runs the Iterative Quantum Phase Estimation algorithm
    recursively, starting with low precision and iteratively refining
    the phase estimate. Each iteration uses the result from the previous
    step to compute the next bit of the eigenvalue.

    Args:
        r: Total number of phase estimation iterations (precision in bits).
            After r iterations, the eigenvalue is estimated with precision
            2^(-r). Each call to CREATE_IPQE_CIRCUIT refines the estimate
            by one additional bit.

    Notes:
        - The algorithm builds the phase estimate from least to most significant
          bit, feeding each new bit back into subsequent iterations.
        - Hartree-Fock reference state is used throughout the estimation.
        - Final energy is computed as E = -2πφ where φ is the estimated phase.

    Example:
        >>> IPQE_RESULTS(8)
        Binary Result: 01010110
        Binary Fraction: 0.01010110
        Phi: 0.34375
        E_0 = -2pi Phi = -2.1559...

    Output:
        Prints the estimated phase in binary, as a binary fraction,
        as a decimal value, and the corresponding energy eigenvalue.
    """
    # Start from least significant bit and work up to most significant
    # This enables iterative refinement of the phase estimate
    k_values = list(range(1, r + 1))
    k_values.reverse()

    # Initialize empty phase string (will be built bit by bit)
    phi = ""

    # Execute IPQE for each iteration
    for k in k_values:
        # Run IPQE with current precision, feeding previous result
        bit_result = CREATE_IPQE_CIRCUIT(r, k, phi)
        # Prepend new bit to build phase from MSB to LSB
        phi = bit_result + phi

    # Print phase estimate in binary format
    print("Binary Result:", phi)
    binary_fraction = "0." + phi
    print("Binary Fraction:", binary_fraction)

    # Convert binary fraction to decimal
    binary_digits = list(phi)
    decimal_fraction = 0

    # Compute decimal value of binary fraction
    for i, val in enumerate(binary_digits):
        frac = int(val) / (2 ** (i + 1))
        decimal_fraction += frac

    # Print output summary
    print("=" * 50)
    print(f"Phase Estimation Result (r = {r} bits)")
    print("=" * 50)
    print(f"  Binary Result:   {phi}")
    print(f"  Binary Fraction: 0.{phi}")
    print(f"  Decimal Phi:     {decimal_fraction:.10f}")
    print(f"  Estimated E_0:   {-2 * np.pi * decimal_fraction:.10f} Hartree")
    print("=" * 50)


IPQE_RESULTS(8)
