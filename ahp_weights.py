import math

DEFAULT_CRITERIA = ["Cost", "Quality", "Delivery_Time", "Reliability"]
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}


def calculate_ahp(pair_comparisons, criteria_list=None):
    """
    Calculate AHP weights and Consistency Ratio (CR) for any dynamic criteria list.
    pair_comparisons: dict mapping (i, j) -> (who, mag) where who is 1 or 2, mag in [1..9]
    """
    active_criteria = criteria_list if criteria_list is not None else DEFAULT_CRITERIA
    n = len(active_criteria)
    A = [[1.0] * n for _ in range(n)]

    for (i, j), (who, mag) in pair_comparisons.items():
        v = float(mag) if who == 1 else 1.0 / float(mag)
        A[i][j] = v
        A[j][i] = 1.0 / v

    gm = [math.prod(row) ** (1.0 / n) for row in A]
    total = sum(gm)
    weights = [g / total for g in gm]

    Aw = [sum(A[i][j] * weights[j] for j in range(n)) for i in range(n)]
    lambda_max = sum(Aw[i] / weights[i] for i in range(n)) / n
    CI = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri_val = RI.get(n, 1.45)
    CR = (CI / ri_val) if ri_val > 0 else 0.0

    return {
        "criteria": active_criteria,
        "matrix": A,
        "weights": weights,
        "lambda_max": lambda_max,
        "CI": CI,
        "CR": CR,
        "is_consistent": CR < 0.10,
    }


def main():
    criteria = DEFAULT_CRITERIA
    n = len(criteria)
    defaults = {
        ("Cost", "Quality"): 0.83,
        ("Cost", "Delivery_Time"): 1.25,
        ("Cost", "Reliability"): 1.0,
        ("Quality", "Delivery_Time"): 1.5,
        ("Quality", "Reliability"): 1.2,
        ("Delivery_Time", "Reliability"): 0.8,
    }

    print("For each pair, first say which criterion is more important, then by how much.")
    print("Scale: 1 = same, 3 = moderately more, 5 = strongly more, 7 = very strongly, 9 = extremely more.")
    print("Press Enter to keep the value in brackets.\n")

    pair_comparisons = {}
    for i in range(n):
        for j in range(i + 1, n):
            d = defaults[(criteria[i], criteria[j])]
            d_who, d_mag = (1, d) if d >= 1 else (2, 1 / d)

            print(f"{criteria[i]} vs {criteria[j]}")
            who = input(f"  which is more important? 1 = {criteria[i]}, 2 = {criteria[j]} [{d_who}]: ").strip()
            who = int(who) if who else d_who

            mag = input(f"  by how much? 1-9 [{d_mag:.2f}]: ").strip()
            mag = float(mag) if mag else d_mag
            while mag < 1 or mag > 9:
                mag = float(input("  the scale runs from 1 to 9, try again: ").strip())

            pair_comparisons[(i, j)] = (who, mag)

    res = calculate_ahp(pair_comparisons, criteria)
    A, weights, lambda_max, CI, CR = res["matrix"], res["weights"], res["lambda_max"], res["CI"], res["CR"]

    print("\nPairwise matrix")
    print(f"{'':15}" + "".join(f"{c[:8]:>10}" for c in criteria))
    for i, c in enumerate(criteria):
        print(f"{c:<15}" + "".join(f"{A[i][j]:>10.3f}" for j in range(n)))

    print("\nAHP weights")
    print("-" * 32)
    for name, w in zip(criteria, weights):
        print(f"{name:<16}{w * 100:6.1f}%")
    print("-" * 32)
    print(f"lambda_max = {lambda_max:.4f}")
    print(f"CI         = {CI:.4f}")
    print(f"CR         = {CR:.4f}")
    print("Consistency: ACCEPTABLE (CR < 0.10)" if CR < 0.10 else "Consistency: TOO HIGH - revise the comparisons")


if __name__ == "__main__":
    main()