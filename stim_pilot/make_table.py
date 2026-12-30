"""LaTeX rows for the Stim table (MWPM) from rates.csv, and the numbers quoted in the text."""
import csv, sys
rows = [x for x in csv.DictReader(open(sys.argv[1])) if x["decoder"] == "mwpm"]
rows.sort(key=lambda x: (int(x["d"]), float(x["p"])))
def e3(v): return f"{1e3*float(v):.3g}"
def pc(v, e): return f"{100*float(v):.1f}"
for x in rows:
    if float(x["p"]) < 0.002: continue
    print(f"{x['d']} & {1e3*float(x['p']):g} & {e3(x['ex'])} & {e3(x['ey'])} & {e3(x['ez'])} & {pc(x['yfrac'],x['yfrac_err'])} & {pc(x['c_share'],x['c_share_err'])} & {float(x['gain_xy']):.3f}({round(1000*float(x['gain_xy_err'])):d}) \\\\")
