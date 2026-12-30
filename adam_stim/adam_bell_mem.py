"""My version of bell_memory.py based on App. C

circuit is:
- stim's surface_code:rotates_memory_z and rotates_memory_z, with distance 3 (9 ancilla qubits) and R rounds, final measurement is cut and
replaced with noiseless round
    - logical qubit starts in perfectly prepared code state, so all 8 checks of first round give detectors, and X flips are kept,
    then bell-paired with noiseless reference qubit by noiseless CNOT

    - error channel is depolarising noise p after every one- and two-qubit gate and on every data qubit before each round; flips of
    probability p after resets and before measurements

    - each depolarising channel is an independent Pauli flip. Pauli flips of single-qubit channel with strength p occur
    with prob. [1-(1-4p/3)^{1/2}]/2, 15 possible two-qubit channels each have prob. [1-(1-16p/15)^{1/8}]/2

    - run for R noisy rounds, reset errors at the start of each round, followed by 1 noiseless round, and noiseless measurements:
        - logical Z measurement, reference Z measurement - if these alone don't match, logical X error
        - logical X measurement, reference X measurement - if these alone don't match, logical Z error
        - if both measurements don't match, logical Y error
"""

import pymatching
import stim
import numpy as np

from stim_pilot.bell_memory import circuit as correct_circuit
from helpers import calculate_per_round_rates

def add_noise(circ, data_qubits, p, post_mr_error=True):
    """adds specified noise to a given syndrome extraction circuit:
        - depolarising noise after every single qubit gate
        - depolarising noise after every two-qubit gate
        - depolarising noise on data qubits before each round
        - probability p Pauli flips after resets and before measurements

    @param circ: the syndrome extraction circuit that noise is added to
    @param data_qubits: indices of data qubits in surface code
    @param p: corresponds to error prob.

    @returns: noise syndrome extraction circuit"""

    noisy = stim.Circuit()

    # list of possible single-qubit gates
    one_qubit_gates = ["H", "S", "S_DAG", "SQRT_X", "SQRT_X_DAG","X", "Y", "Z"]

    # list of possible two-qubit gates
    two_qubit_gates = ["CX", "CZ", "CY", "SWAP", "ISWAP", "SQRT_XX", "SQRT_YY", "SQRT_ZZ"]

    first_tick = True

    # applying other errors operation-by-operation
    for op in circ:
        op_name = op.name
        targets = op.targets_copy()

        if op_name == "TICK":
            noisy.append(op)

            if first_tick:
                noisy.append("DEPOLARIZE1", data_qubits, p)
                first_tick = False

        # reset errors - Pauli flips
        if op_name == "R":
            noisy.append(op_name, targets)
            noisy.append("X_ERROR", targets, p)

        elif op_name == "RX":
            noisy.append(op_name, targets)
            noisy.append("Z_ERROR", targets, p)

        # Measurement errors - Pauli flips
        elif op_name == "M":
            noisy.append("X_ERROR", targets, p)
            noisy.append(op_name, targets)

        elif op_name == "MR":

            noisy.append("X_ERROR", targets, p)
            noisy.append(op_name, targets)

            if post_mr_error:
                noisy.append("X_ERROR", targets, p)

        elif op_name == "MX":
            noisy.append("Z_ERROR", targets, p)
            noisy.append(op_name, targets)

        elif op_name == "MXR":

            noisy.append("Z_ERROR", targets, p)
            noisy.append(op_name, targets)

            noisy.append("Z_ERROR", targets, p)

        # single-qubit gates - single-qubit depolarising noise
        elif op_name in one_qubit_gates:
            noisy.append(op_name, targets)
            noisy.append("DEPOLARIZE1", targets, p)

        # two-qubit gates - two-qubit depolarising noise
        elif op_name in two_qubit_gates:
            noisy.append(op_name, targets)
            noisy.append("DEPOLARIZE2", targets, p)

        # other operations are untouched
        else:
            noisy.append(op)

    return noisy


def circuit(d, p, R):
    """Implementation of stim circuit described above

    @params: d: the distance of lattice of rotated surface code (d^2 ancilla qubits in each code)
    @params p: variable corresponding to error probability
    @params R: the n.o. noisy error correction rounds (followed by a noiseless round and noiseless measurements)"""

    # generating rotated memory circuits x and z with stim
    base_circ = stim.Circuit.generated("surface_code:rotated_memory_z", distance=d, rounds=10) # 10 rounds to generate repeated CircuitRepeatBlocks
    # extracting state initialisation and syndrome extraction from base_circ so it can be modified

    # finding index of first CircuitRepeatBlock
    circ_rep_idx = [i for i, block in enumerate(base_circ) if isinstance(block, stim.CircuitRepeatBlock)][0]

    # defining circuit parts
    prep = base_circ[:circ_rep_idx] # state preperation part - stops at first CircuitRepeatBlock
    round = base_circ[circ_rep_idx].body_copy() # repeated syndrome extraction - each syndrome extraction is one CircuitRepeatBlock

    # removing detectors from prep
    new_prep = stim.Circuit()
    for op in prep:
        if op.name != "DETECTOR":
            new_prep.append(op)

    prep=new_prep

    # adding noiseless bell reference qubit to circuit

    # finding reference qubit index (max qubit index + 1)
    ref = max(base_circ.get_final_qubit_coordinates())+1

    # constructing circuit to initialise reference in |+>
    ref_prep = stim.Circuit()
    ref_prep.append("R", [ref])
    ref_prep.append("H", [ref])

    # finding physical qubits for controlled X, for rotated_memory_z circuit, logical X done by vertical qubit string
    # from boundary to boundary, so we take logical X over first col of qubits
    all_qubits = base_circ.get_final_qubit_coordinates().items()
    X_qubits = [q for q, coord in all_qubits if coord[0] == 1 and coord[1] % 2 == 1] # identifying qubits in top col

    # Applying controlled X to each physical X qubit to perform logical CNOT
    for q in X_qubits:
        ref_prep.append("CX", [ref, q])

    # generating noisy syndrome extraction circuit

    # extracting data qubits in code, ancillas are measured at the end of round circuit
    ancillas = set()
    for op in round:
        if op.name == "MR":
            for target in op.targets_copy():
                if target.is_qubit_target:
                    ancillas.add(target.value)

    data_qubits = sorted(set(base_circ.get_final_qubit_coordinates().keys()) - ancillas)

    # constructing noisy syndrome extraction circuit with above helper
    noisy_round = add_noise(round, data_qubits, p)
    final_noisy_round = add_noise(round, data_qubits, p, False)

    # constructing measurement circuit, to measure Z_L * Z_R and X_L * X_R

    measurement = stim.Circuit()

    # identifying physical qubits for logical Z by finding qubits in first row (Z operations are full horizontal strings)
    Z_qubits = [q for q, coord in all_qubits if coord[1] == 1 and coord[0] % 2 == 1] # identifying qubits in top col

    # measuring logical Z and reference Z product using MPP
    measurement.append("MPP", [stim.target_z(ref), stim.target_combiner(),
                               *[target for i, q in enumerate(Z_qubits) for target in ([stim.target_combiner()] if i>0 else []) + [stim.target_z(q)]]])

    # making the Z product an observable
    measurement.append("OBSERVABLE_INCLUDE", [stim.target_rec(-1)], 0)

    # measuring logical X and reference X product using MPP
    measurement.append("MPP", [stim.target_x(ref), stim.target_combiner(),
                               *[target for i, q in enumerate(X_qubits) for target in ([stim.target_combiner()] if i>0 else []) + [stim.target_x(q)]]])
    # making the X product an observable
    measurement.append("OBSERVABLE_INCLUDE", [stim.target_rec(-1)], 1)

    # constructing completed circuit

    complete_circ = stim.Circuit()

    complete_circ += prep # noiseless state prep
    complete_circ += ref_prep # noiseless bell state prep
    complete_circ.append("X_error", sorted(ancillas), p) # reset errors after first syndrome extraction in prep
    complete_circ += (R-1) * noisy_round # R noisy rounds
    complete_circ += final_noisy_round
    complete_circ += round # 1 noiseless round
    complete_circ += measurement # measuring Z_L * Z_R and X_L * X_R


    return complete_circ

def sample_circuit(circ, shots):
    """samples a given circuit to return error rates

    @param circ: the given circuit to be sampled
    @param shots: the n.o. shots to sample the cirucit with

    @returns: error rates for logical X, Y and Z errors - I_rate, X rate, Y rate, Z rate"""

    # defining decoder and sampler
    decoder = pymatching.Matching.from_detector_error_model(circ.detector_error_model(decompose_errors=True))
    sampler = circ.compile_detector_sampler(seed=7)

    # sampling circuit over n.o. shots
    detector_events, actual_observable_flips = sampler.sample(shots, separate_observables=True)

    # predicting observable flips from syndrome with decoder
    predicted_observable_flips = decoder.decode_batch(detector_events)

    # logical errors are predicted observable flips XOR actual observable flips
    errors = actual_observable_flips ^ predicted_observable_flips

    # seperating X and Z logical errors (Y errors are combined X and Z errors)
    X_errors = errors[:, 1].astype(bool)
    Z_errors = errors[:, 0].astype(bool)

    # calculating error rates
    I_rate = np.mean(~X_errors & ~Z_errors)
    X_rate = np.mean(X_errors & ~Z_errors)
    Z_rate = np.mean(~X_errors & Z_errors)
    Y_rate = np.mean(X_errors & Z_errors)

    return I_rate, X_rate, Y_rate, Z_rate


if __name__ == "__main__":
    d=5
    p=3e-3
    R=5

    circ = circuit(d, p, R) # circuit with R=5
    circ2 = circuit(d, p, 15) # circuit with R=15

    # checking that detectors and observables do not fire when there is no noise
    s = circ.without_noise().compile_detector_sampler().sample(100, append_observables=True)
    assert not s.max()
    print("Detectors and Observables do not fire when there is no noise - test passed\n")


    # sampling error rates from circuit
    I_rate, X_rate, Y_rate, Z_rate = sample_circuit(circ, int(1000000))

    print("----------------------------------------------------------------------------------")
    print(f"d={d}, p={p}, R={R}:\n")

    print(f"I_rate: {I_rate}")
    print(f"X_rate: {X_rate}")
    print(f"Y_rate: {Y_rate}")
    print(f"Z_rate: {Z_rate}")

    print("----------------------------------------------------------------------------------\n")

    # checking that rates sum to 1
    assert np.isclose(I_rate + X_rate + Y_rate + Z_rate, 1)
    print("Error and non-Error rates sum to 1 - test passed\n")

    # checking that error rates are equal between my circuit and pre-existing circuit
    correct = correct_circuit(d, p, R)
    correct_I_rate, correct_X_rate, correct_Y_rate, correct_Z_rate = sample_circuit(correct, int(1000000))

    assert I_rate == correct_I_rate and X_rate == correct_X_rate and Y_rate == correct_Y_rate and Z_rate == correct_Z_rate

    print("Error rates match existing bell memory circuit implementation - test passed\n")



    _, P5_X, P5_Y, P5_Z = sample_circuit(circ, 1000000)
    _, P15_X, P15_Y, P15_Z = sample_circuit(circ2, 1000000)

    eff_X = calculate_per_round_rates(P5_X+P5_Y, P15_X+P15_Y)
    eff_Z = calculate_per_round_rates(P5_Z+P5_Y, P15_Z+P15_Y)
    eff_Y = calculate_per_round_rates(P5_X+P5_Z, P15_X+P15_Z)

    print("----------------------------------------------------------------------------------")
    print(f"epsilon_X: {eff_X}")
    print(f"epsilon_Z: {eff_Z}")
    print(f"epsilon_Y: {eff_Y}")
    print("----------------------------------------------------------------------------------\n")
