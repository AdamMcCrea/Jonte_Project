

def calculate_per_round_rates(P_5, P_15):
    """calculates the pre-round effective error rates for a given overall error probability for 5 (P1) and 15 (P2) rounds"""

    return (1 - ((1 - 2 * P_15) / (1 - 2 * P_5)) ** (1 / 10)) / 2