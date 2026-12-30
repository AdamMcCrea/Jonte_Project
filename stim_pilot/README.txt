stim-pilot: circuit-level simulations behind Sec. IV B and Table V (App. C) of
"Which magic state should a quantum memory hold?" (Bozzetto, Patchett-McCrea, Hance)

Software: Python 3.13, stim 1.16.0, pymatching 2.4.0 (pip install stim pymatching), numpy, scipy.

bell_memory.py
  Builds the memory circuit. Stim's rotated surface-code memory round with the noise model of Sec. IV B
  (depolarising noise p after every one- and two-qubit gate and on every data qubit before each round; flips of
  probability p after resets and before measurements). A perfectly prepared code state, Bell-paired with a
  noiseless reference qubit, then R noisy rounds, one noiseless round, and noiseless measurements of
  Z_L Z_ref (observable 0, flipped by logical X or Y) and X_L X_ref (observable 1, flipped by logical Z or Y).
  The ancillas' reset error is moved to the start of each noisy round so that the noiseless round starts clean.
  Check: the X- and Z-basis slopes agree with Stim's standard rotated_memory_x/z circuits (d = 5, p = 5e-3:
  3.63e-3 and 3.11e-3 per round in both).

sample_classes.py  OUT  d,p,R,shots  [...]
  Samples each (d, p, R), decodes with PyMatching (uncorrelated MWPM, and correlated matching), and appends
  one row per decoder to OUT: d, p, R, decoder, shots, counts of no error / X / Z / Y, seconds.
  Command used for classes.csv:
    python3 sample_classes.py classes.csv 3,0.001,3,20000000 3,0.001,9,20000000 3,0.002,3,5000000
      3,0.002,9,5000000 3,0.003,3,5000000 3,0.003,9,5000000 3,0.005,3,2000000 3,0.005,9,2000000
      5,0.005,5,2000000 5,0.005,15,2000000 5,0.003,5,10000000 5,0.003,15,10000000 7,0.005,7,2000000
      7,0.005,21,2000000 7,0.003,7,5000000 7,0.003,21,5000000 5,0.002,5,20000000 5,0.002,15,20000000
      7,0.002,7,20000000 7,0.002,21,20000000
  Seeds are fixed per (d, p, R).

fault_distance.py  OUT  3 5 7
  The smallest undetectable logical error of each class (X only, Z only, Y), by Stim's
  search_for_undetectable_logical_errors on circuits with d rounds. Written to fault_distances.csv.

analyse_classes.py  classes.csv  >  rates.csv
  Per-round eigenvalues from the two round counts R1 = d and R2 = 3d, lambda_k = (Lambda_k(R2)/Lambda_k(R1))^(1/(R2 - R1)),
  then eps_k, the share of logical Y errors, the covariance share 4c/(1 - lambda_y), kappa, the ratio of the per-round
  infidelities of |T> and |H>, and the gains in distillable lifetime of |H> over the xy and yz frames, with errors from
  300 multinomial bootstrap resamples of the counts.

make_table.py  rates.csv
  The rows of Table V (MWPM).

standard_check.py
  The X- and Z-basis slopes of Stim's standard rotated_memory_x/z circuits at d = 5, p = 5e-3 (1e6 shots at R = 5 and 15),
  for comparison with the Bell-reference circuit: 3.63e-3 and 3.11e-3 per round.

The paper's reproduction notebook (magic-state-memory-reproduce.nb, module stim) recomputes every quoted rate and
gain from classes.csv in Mathematica, and reads fault_distances.csv.
