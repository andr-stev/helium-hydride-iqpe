"""Qiskit Nature module for constructing the HeH+ Hamiltonian.

This module provides functionality to build and map the second-quantized
Hamiltonian of helium hydride ion (HeH+) to a qubit operator using
Jordan-Wigner mapping.
"""
import numpy as np
from qiskit.quantum_info import SparsePauliOp
from qiskit_nature.second_q.drivers import PySCFDriver
from qiskit_nature.second_q.mappers import InterleavedQubitMapper, JordanWignerMapper
from qiskit_nature.units import DistanceUnit


def HeH_HAMILTONIAN() -> SparsePauliOp:
    """Construct the qubit Hamiltonian for helium hydride (HeH+) molecule.

    This function builds the electronic structure Hamiltonian for HeH+ using
    PySCF for the initial second-quantized representation, then maps it to
    a qubit operator suitable for quantum computation.

    Returns:
        SparsePauliOp: The simplified qubit Hamiltonian operator representing
            the HeH+ system, including nuclear repulsion energy. The operator
            acts on the number of qubits determined by the basis set and
            molecular geometry.

    Notes:
        - Nuclear repulsion energy (1.370925 a.u.) is added as an identity
          operator to account for classical nucleus-nucleus interactions.
        - Jordan-Wigner mapping is applied with an interleaved qubit mapper
          for the quantum transformation.
    """
    # Initialize PySCF driver for electronic structure calculation
    driver = PySCFDriver(
        atom="He 0 0 0; H 0 0 0.772",  # HeH+ geometry: He at origin, H at 0.772 Å
        basis="sto3g",                   # STO-3G basis set for minimal description
        charge=1,                       # HeH+ ion has +1 charge
        spin=0,                         # Singlet spin state (S=0)
        unit=DistanceUnit.ANGSTROM      # Atomic positions in Angstroms
    )

    # Run PySCF to generate second-quantized operator and molecular properties
    problem = driver.run()

    # Define qubit mapping strategy
    mapper = JordanWignerMapper()
    interleaved_mapper = InterleavedQubitMapper(mapper)

    # Map second-quantized operator to qubit operator
    # This transforms fermionic creation/annihilation operators to qubit operators
    qubit_op = interleaved_mapper.map(problem.hamiltonian.second_q_op())
    assert qubit_op is SparsePauliOp
    number_of_qubits = qubit_op.num_qubits
    assert number_of_qubits is not None

    # Add nuclear repulsion energy as identity operator
    # Nuclear repulsion is a constant energy term independent of electronic state
    nuclear_repulsion = np.array(1.370925)
    identity_pauli_string = "I" * number_of_qubits
    nuclear_op = SparsePauliOp([identity_pauli_string], nuclear_repulsion)

    # Combine electronic Hamiltonian with nuclear repulsion and simplify
    # The simplify method removes redundant Pauli terms for computational efficiency
    helium_hydride_hamiltonian = (qubit_op + nuclear_op).simplify()

    return helium_hydride_hamiltonian
