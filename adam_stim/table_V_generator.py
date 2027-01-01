# file to generate table V epsilons

import csv

from adam_stim.adam_bell_mem import run_bell_mem


def generate_row(d, p):
    """generates row of table V epsilons with shots=1e7"""

    # generating epsilons
    _, _, epsilons = run_bell_mem(d, p, 10000000)

    # returning csv row
    return [d, p, epsilons[0], epsilons[1], epsilons[2]]

if __name__ == "__main__":
    """generates epsilons for table V, outputs to table_V_epsilons.csv"""

    head = ["d", "p", "epsilon_X", "epsilon_Y", "epsilon_Z"]

    d_series = [3, 5, 7]
    p_series = [2e-3, 3e-3, 5e-3]

    with open("table_V_epsilons.csv", mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(head)

        # d=3, p=1 (only row using p=1)
        writer.writerow(generate_row(3, 1e-3))
        print(f"Written for d={3}, p={1e-3}")

        # writing epsilons for all other d and p values
        for d in d_series:
            for p in p_series:
                writer.writerow(generate_row(d, p))
                print(f"Written for d={d}, p={p}")

        print("Finished writing to CSV file")





