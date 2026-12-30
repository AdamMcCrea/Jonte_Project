

def calculate_per_round_rates(P, R):
    """calculates the pre-round effective error rates for a given overall error probability and n.o. rounds"""

    return (1-(1-(2*P))**(1/R))/2