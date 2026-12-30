"""Rotated surface-code memory with a noiseless Bell-pair reference qubit, for all three logical classes.

Noise model of Sec. IV B (Stim's generated model): depolarising noise of strength p after every one- and
two-qubit gate and on every data qubit before each round, flips of probability p after resets and before
measurements. A perfectly prepared code state, Bell-paired with a noiseless reference qubit, then R noisy rounds,
then one noiseless round and noiseless measurements of Z_L Z_ref and X_L X_ref.
Observable 0 = Z_L Z_ref (flipped by logical X or Y); observable 1 = X_L X_ref (flipped by logical Z or Y).
"""
import stim
import sys

NOISE = {"DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR", "Z_ERROR", "Y_ERROR", "PAULI_CHANNEL_1", "PAULI_CHANNEL_2"}


def _parts(d, p):
    kw = dict(distance=d, rounds=3, after_clifford_depolarization=p, before_round_data_depolarization=p,
              before_measure_flip_probability=p, after_reset_flip_probability=p)
    cz = stim.Circuit.generated("surface_code:rotated_memory_z", **kw)
    cx = stim.Circuit.generated("surface_code:rotated_memory_x", **kw)
    coords, resets, body = stim.Circuit(), [], None
    for inst in cz:
        if isinstance(inst, stim.CircuitRepeatBlock):
            body = inst.body_copy()
        elif inst.name == "QUBIT_COORDS":
            coords.append(inst)
        elif inst.name == "R":
            resets.append([t.value for t in inst.targets_copy()])
    data, anc = resets[0], resets[1]
    ops = [inst for inst in body if inst.name not in ("DETECTOR", "SHIFT_COORDS")]
    # the body ends with MR then the ancillas' reset error; move that error to the start of the round, so that
    # every noisy round has it and the noiseless final round is preceded by clean resets
    assert ops[-1].name == "X_ERROR" and ops[-2].name == "MR"
    ops = [ops[-1]] + ops[:-1]
    noisy, clean = stim.Circuit(), stim.Circuit()
    for inst in ops:
        noisy.append(inst)
        if inst.name not in NOISE:
            clean.append(inst)
    # logical supports from the final data measurement and observable of each generated circuit
    def support(c):
        meas, obs = None, None
        flat = c.flattened()
        recs = []
        for inst in flat:
            if inst.name in ("M", "MR", "MX", "MRX"):
                recs += [t.value for t in inst.targets_copy()]
            if inst.name == "OBSERVABLE_INCLUDE":
                obs = [recs[len(recs) + t.value] for t in inst.targets_copy()]
        return sorted(obs)
    zl, xl = support(cz), support(cx)
    # the memory_x circuit measures data in the X basis with the same qubit indices
    return coords, data, anc, noisy, clean, zl, xl


def circuit(d, p, rounds, mode="both"):
    """mode: 'both' (two observables), 'X', 'Z', 'Y' (one observable, plus detectors that exclude the other classes)."""
    coords, data, anc, noisy, clean, zl, xl = _parts(d, p)
    ref = max(data + anc) + 1
    n = len(anc)
    c = stim.Circuit()
    c += coords
    c.append("R", data + anc + [ref])
    c.append("H", [ref])
    c += clean                          # noiseless projection round: n records
    for q in xl:
        c.append("CX", [ref, q])        # controlled-X_L: Bell pair between the logical qubit and ref
    def dets():
        for i in range(n):
            c.append("DETECTOR", [stim.target_rec(-n + i), stim.target_rec(-2 * n + i)])
    for _ in range(rounds):
        c += noisy
        dets()
    c += clean
    dets()
    c += stim.Circuit("MPP " + "*".join(f"Z{q}" for q in zl + [ref]) + " " + "*".join(f"X{q}" for q in xl + [ref]))
    zz, xx = stim.target_rec(-2), stim.target_rec(-1)
    if mode == "both":
        c.append("OBSERVABLE_INCLUDE", [zz], 0)
        c.append("OBSERVABLE_INCLUDE", [xx], 1)
    elif mode == "X":       # flips ZZ only
        c.append("DETECTOR", [xx]); c.append("OBSERVABLE_INCLUDE", [zz], 0)
    elif mode == "Z":       # flips XX only
        c.append("DETECTOR", [zz]); c.append("OBSERVABLE_INCLUDE", [xx], 0)
    elif mode == "Y":       # flips both
        c.append("DETECTOR", [zz, xx]); c.append("OBSERVABLE_INCLUDE", [zz], 0)
    return c


if __name__ == "__main__":
    c = circuit(5, 5e-3, 5)
    print(c)
    print(c.num_detectors, c.num_observables, len(c.shortest_graphlike_error()))
    # noiseless check: no detector or observable fires
    s = c.without_noise().compile_detector_sampler().sample(100, append_observables=True)
    print("noiseless max", s.max())


    # I_rate, X_rate, Y_rate, Z_rate = sample_circuit(c, int(1000000))
    #
    # print("----------------------------------------------------------------------------------")
    # print(f"d={5}, p={5e-3}, R={5}:\n")
    #
    # print(f"epsilon_I: {I_rate}")
    # print(f"epsilon_X: {X_rate}")
    # print(f"epsilon_Y: {Y_rate}")
    # print(f"epsilon_Z: {Z_rate}")
    #
    # print("----------------------------------------------------------------------------------\n")


