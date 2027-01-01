import numpy as np
import pymatching


def calculate_per_round_rates(P_d, P_3d, d=5):
    """calculates the pre-round effective error rates for a given overall error probability for 5 (P1) and 15 (P2) rounds"""

    return (1 - ((1 - 2 * P_3d) / (1 - 2 * P_d)) ** (1 / ((3 * d) - d))) / 2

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
    Z_errors = errors[:, 1].astype(bool)
    X_errors = errors[:, 0].astype(bool)

    # calculating error rates
    I_rate = np.mean(~X_errors & ~Z_errors)
    X_rate = np.mean(X_errors & ~Z_errors)
    Z_rate = np.mean(~X_errors & Z_errors)
    Y_rate = np.mean(X_errors & Z_errors)

    return I_rate, X_rate, Y_rate, Z_rate