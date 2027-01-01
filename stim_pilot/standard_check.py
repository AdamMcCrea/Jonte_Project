"""Per-round X- and Z-basis errors from Stim's standard rotated memory circuits (d = 5, p = 5e-3, R = 5 and 15, 1e6 shots, MWPM)."""
import stim, pymatching
def rate(basis, d, p, R, shots):
    c = stim.Circuit.generated('surface_code:rotated_memory_' + basis, distance=d, rounds=R, after_clifford_depolarization=p,
        before_round_data_depolarization=p, before_measure_flip_probability=p, after_reset_flip_probability=p)
    m = pymatching.Matching.from_detector_error_model(c.detector_error_model(decompose_errors=True))
    det, obs = c.compile_detector_sampler(seed=7).sample(shots, separate_observables=True)
    return (m.decode_batch(det) != obs).mean()


def run_standard_check(d, p, R1, R2, shots):
    """runs standard check to predict per round error rates for bell memory circuit"""
    epsilons = []
    for b in ['x', 'z']:
        P1, P2 = rate(b, d, p, R1, shots), rate(b, d, p, R2, shots)
        epsilons.append((b, (1 - ((1 - 2*P2)/(1 - 2*P1))**(1/(R2-R1)))/2))

    return epsilons

if __name__ == "__main__":
    for b in ['x', 'z']:
        P1, P2 = rate(b, 5, 0.005, 5, 1000000), rate(b, 5, 0.005, 15, 1000000)
        print(b, (1 - ((1 - 2*P2)/(1 - 2*P1))**(1/10))/2)
