from adam_stim.adam_bell_mem import circuit
from adam_stim.helpers import sample_circuit, calculate_per_round_rates

if __name__ == "__main__":

    d=7
    p=2e-3

    circ = circuit(d, p, 5) # circuit with R=5
    circ2 = circuit(d, p, 15) # circuit with R=15

    I_rate_d, Pd_X, Pd_Y, Pd_Z = sample_circuit(circ, 1000000)  # R=5
    I_rate_3d, P3d_X, P3d_Y, P3d_Z = sample_circuit(circ2, 1000000)  # R=15

    eff_X = calculate_per_round_rates(Pd_Z + Pd_Y, P3d_Z + P3d_Y)
    eff_Z = calculate_per_round_rates(Pd_X + Pd_Y, P3d_X + P3d_Y)
    eff_Y = calculate_per_round_rates(Pd_X + Pd_Z, P3d_X + P3d_Z)

    print("----------------------------------------------------------------------------------")
    print(f"Per Round Error Rates for d={d}, p={p}, R={5}, {15}\n")

    print(f"Epsilon_X: {eff_X}")
    print(f"Epsilon_Y: {eff_Y}")
    print(f"Epsilon_Z: {eff_Z}")

    print("----------------------------------------------------------------------------------\n")

    circ = circuit(d, p, d)  # circuit with R=5
    circ2 = circuit(d, p, 3*d)  # circuit with R=15

    I_rate_d, Pd_X, Pd_Y, Pd_Z = sample_circuit(circ, 1000000)  # R=d
    I_rate_3d, P3d_X, P3d_Y, P3d_Z = sample_circuit(circ2, 1000000)  # R=3d

    eff_X = calculate_per_round_rates(Pd_Z + Pd_Y, P3d_Z + P3d_Y)
    eff_Z = calculate_per_round_rates(Pd_X + Pd_Y, P3d_X + P3d_Y)
    eff_Y = calculate_per_round_rates(Pd_X + Pd_Z, P3d_X + P3d_Z)

    print("----------------------------------------------------------------------------------")
    print(f"Per Round Error Rates for d={d}, p={p}, R={d}, {3*d}\n")

    print(f"Epsilon_X: {eff_X}")
    print(f"Epsilon_Y: {eff_Y}")
    print(f"Epsilon_Z: {eff_Z}")

    print("----------------------------------------------------------------------------------\n")

    """-------------------------------------------------------------------------------------------------------------"""

    d=3
    p=5e-3

    circ = circuit(d, p, 5) # circuit with R=5
    circ2 = circuit(d, p, 15) # circuit with R=15

    I_rate_d, Pd_X, Pd_Y, Pd_Z = sample_circuit(circ, 1000000)  # R=5
    I_rate_3d, P3d_X, P3d_Y, P3d_Z = sample_circuit(circ2, 1000000)  # R=15

    eff_X = calculate_per_round_rates(Pd_Z + Pd_Y, P3d_Z + P3d_Y)
    eff_Z = calculate_per_round_rates(Pd_X + Pd_Y, P3d_X + P3d_Y)
    eff_Y = calculate_per_round_rates(Pd_X + Pd_Z, P3d_X + P3d_Z)

    print("----------------------------------------------------------------------------------")
    print(f"Per Round Error Rates for d={d}, p={p}, R={5}, {15}\n")

    print(f"Epsilon_X: {eff_X}")
    print(f"Epsilon_Y: {eff_Y}")
    print(f"Epsilon_Z: {eff_Z}")

    print("----------------------------------------------------------------------------------\n")

    circ = circuit(d, p, d) # circuit with R=5
    circ2 = circuit(d, p, 3*d) # circuit with R=15

    I_rate_d, Pd_X, Pd_Y, Pd_Z = sample_circuit(circ, 1000000)  # R=5
    I_rate_3d, P3d_X, P3d_Y, P3d_Z = sample_circuit(circ2, 1000000)  # R=15

    eff_X = calculate_per_round_rates(Pd_Z + Pd_Y, P3d_Z + P3d_Y)
    eff_Z = calculate_per_round_rates(Pd_X + Pd_Y, P3d_X + P3d_Y)
    eff_Y = calculate_per_round_rates(Pd_X + Pd_Z, P3d_X + P3d_Z)

    print("----------------------------------------------------------------------------------")
    print(f"Per Round Error Rates for d={d}, p={p}, R={d}, {3*d}\n")

    print(f"Epsilon_X: {eff_X}")
    print(f"Epsilon_Y: {eff_Y}")
    print(f"Epsilon_Z: {eff_Z}")

    print("----------------------------------------------------------------------------------\n")