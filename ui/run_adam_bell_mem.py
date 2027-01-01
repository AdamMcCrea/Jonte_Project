# UI script to run adam_bell_memory circuit with inputs

from adam_stim.adam_bell_mem import run_bell_mem

if __name__ == "__main__":

    # taking inputs for d and p
    print(">>Enter code distance 'd'>> ")
    d=int(input())

    print (">>Enter error probability 'p'e-3>> ")
    p=int(input())*0.001

    # running circuit for R=d, 3d, for 10^7 shots
    print(">>Running...")

    d_rates, d3_rates, epsilons = run_bell_mem(d, p)



    # printing outputs
    print("----------------------------------------------------------------------------------")
    print(f"d={d}, p={p}, R={d}:\n")

    print(f"I_rate: {d_rates[0]}")
    print(f"X_rate: {d_rates[1]}")
    print(f"Y_rate: {d_rates[2]}")
    print(f"Z_rate: {d_rates[3]}")

    print("----------------------------------------------------------------------------------\n")
    #--------------------------------------------------------------------------------------------------------------
    print("----------------------------------------------------------------------------------")
    print(f"d={d}, p={p}, R={3*d}:\n")

    print(f"I_rate: {d3_rates[0]}")
    print(f"X_rate: {d3_rates[1]}")
    print(f"Y_rate: {d3_rates[2]}")
    print(f"Z_rate: {d3_rates[3]}")

    print("----------------------------------------------------------------------------------\n\n\n")
    # --------------------------------------------------------------------------------------------------------------
    print("----------------------------------------------------------------------------------")
    print(f"Per Round Error Rates for d={d}, p={p}, R={d}, {3*d}\n")

    print(f"Epsilon_X: {epsilons[0]}")
    print(f"Epsilon_Y: {epsilons[1]}")
    print(f"Epsilon_Z: {epsilons[2]}")

    print("----------------------------------------------------------------------------------\n")


