"""Smallest undetectable logical error of each class (X, Z, Y) in the Bell-reference memory, d rounds, by Stim's search."""
import sys, csv, time, bell_memory as bm
w = csv.writer(open(sys.argv[1], "w", newline=""))
w.writerow(["d", "rounds", "class", "weight", "seconds"])
for d in [int(x) for x in sys.argv[2:]]:
    for m in ["X", "Z", "Y"]:
        t = time.time()
        e = bm.circuit(d, 1e-3, d, mode=m).search_for_undetectable_logical_errors(
            dont_explore_detection_event_sets_with_size_above=4, dont_explore_edges_with_degree_above=9999,
            dont_explore_edges_increasing_symptom_degree=False, canonicalize_circuit_errors=True)
        w.writerow([d, d, m, len(e), round(time.time() - t, 1)])
        print(d, m, len(e), flush=True)
