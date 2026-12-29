"""Per-round rates from classes.csv (two round counts per point) with multinomial bootstrap errors."""
import sys, csv, math, numpy as np
from scipy.optimize import brentq

rows = list(csv.reader(open(sys.argv[1])))
data = {}
for r in rows:
    d, p, R, dec, shots = int(r[0]), float(r[1]), int(r[2]), r[3], int(r[4])
    data.setdefault((d, p, dec), {})[R] = np.array([int(x) for x in r[5:9]], float)

def lams(c):
    n = c.sum(); q0, qx, qz, qy = c / n
    return np.array([1 - 2 * (qz + qy), 1 - 2 * (qx + qz), 1 - 2 * (qx + qy)])   # Lambda_x, Lambda_y, Lambda_z

def life(la, lb):  # first continuous m with (la^m + lb^m)/sqrt2 = 1
    f = lambda m: (la ** m + lb ** m) / math.sqrt(2) - 1
    hi = 1.0
    while f(hi) > 0: hi *= 2
    return brentq(f, 0, hi)

def stats(c1, c2, R1, R2):
    l1, l2 = lams(c1), lams(c2)
    lam = (l2 / l1) ** (1 / (R2 - R1))
    ex, ey, ez = (1 - lam) / 2
    lx, ly, lz = lam
    cov = (ly - lx * lz) / 4
    qY = (ex + ez - ey) / 2; qX = (ez + ey - ex) / 2; qZ = (ex + ey - ez) / 2
    rH, rT, rYZ = (ex + ez) / 2, (ex + ey) / 2, (ey + ez) / 2
    mxz, mxy, myz = life(lx, lz), life(lx, ly), life(ly, lz)
    lo, hi = sorted([lx, lz])
    kappa = math.log(hi) / math.log(lo)
    return dict(ex=ex, ey=ey, ez=ez, c_share=4 * cov / (1 - ly), yfrac=qY / ((qX + qZ) / 2), kappa=kappa,
                rateT_over_H=rT / rH, rateYZ_over_H=rYZ / rH, gain_xy=mxz / mxy, gain_yz=mxz / myz)

rng = np.random.default_rng(1)
keys = ["ex", "ey", "ez", "yfrac", "c_share", "kappa", "rateT_over_H", "rateYZ_over_H", "gain_xy", "gain_yz"]
print("d,p,decoder,R1,R2," + ",".join(k + "," + k + "_err" for k in keys))
for (d, p, dec), byR in sorted(data.items()):
    if len(byR) < 2: continue
    R1, R2 = sorted(byR)[:2]
    c1, c2 = byR[R1], byR[R2]
    s = stats(c1, c2, R1, R2)
    boots = []
    for _ in range(300):
        b1 = rng.multinomial(int(c1.sum()), c1 / c1.sum()).astype(float)
        b2 = rng.multinomial(int(c2.sum()), c2 / c2.sum()).astype(float)
        try: boots.append(stats(b1, b2, R1, R2))
        except Exception: pass
    errs = {k: float(np.std([b[k] for b in boots])) for k in keys}
    print(f"{d},{p},{dec},{R1},{R2}," + ",".join(f"{s[k]:.5g},{errs[k]:.2g}" for k in keys))
