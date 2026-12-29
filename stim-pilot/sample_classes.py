"""Sample the logical class probabilities Q_X, Q_Y, Q_Z of the Bell-reference memory and fit per-round rates.

For each (d, p, R) sample shots, decode with PyMatching (uncorrelated, and correlated matching), and classify:
  obs0 = Z_L Z_ref wrong, obs1 = X_L X_ref wrong:  X class = (1,0), Z class = (0,1), Y class = (1,1).
Output: one CSV row per (d, p, R, decoder) with counts.
"""
import sys, time, csv, numpy as np, stim, pymatching
import bell_memory as bm

def run(d, p, R, shots, batch=200_000, seed=None):
    c = bm.circuit(d, p, R)
    dem = c.detector_error_model(decompose_errors=True)
    dec = {"mwpm": pymatching.Matching.from_detector_error_model(dem),
           "corr": pymatching.Matching.from_detector_error_model(dem, enable_correlations=True)}
    sampler = c.compile_detector_sampler(seed=seed)
    counts = {k: np.zeros(4, dtype=np.int64) for k in dec}
    done = 0
    while done < shots:
        n = min(batch, shots - done)
        det, obs = sampler.sample(n, separate_observables=True)
        for k, m in dec.items():
            pred = m.decode_batch(det, enable_correlations=(k == "corr"))
            wrong = (pred != obs).astype(np.int64)
            cls = wrong[:, 0] + 2 * wrong[:, 1]          # 0 none, 1 X, 2 Z, 3 Y
            counts[k] += np.bincount(cls, minlength=4)
        done += n
    return counts

if __name__ == "__main__":
    out = sys.argv[1]
    jobs = [(int(a), float(b), int(r), int(s)) for a, b, r, s in (x.split(",") for x in sys.argv[2:])]
    with open(out, "a", newline="") as f:
        w = csv.writer(f)
        for d, p, R, shots in jobs:
            t = time.time()
            cnt = run(d, p, R, shots, seed=hash((d, p, R)) % 2**31)
            for k, v in cnt.items():
                w.writerow([d, p, R, k, shots, *v.tolist(), round(time.time() - t, 1)])
            f.flush()
            print(d, p, R, {k: v.tolist() for k, v in cnt.items()}, round(time.time() - t, 1), "s", flush=True)
