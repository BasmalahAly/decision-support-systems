import math

DEFAULT_CRITERIA = ["Cost", "Quality", "Delivery_Time", "Reliability"]
SAATY_SCALE = (1, 3, 5, 7, 9)
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}


def calculate_ahp(pair_comparisons, criteria_list=None):
    """Derive AHP weights from complete pairwise judgments on Saaty's scale."""
    active_criteria = list(criteria_list if criteria_list is not None else DEFAULT_CRITERIA)
    n = len(active_criteria)
    if n < 2:
        raise ValueError("AHP requires at least two criteria.")

    expected_pairs = {(i, j) for i in range(n) for j in range(i + 1, n)}
    missing = expected_pairs - set(pair_comparisons)
    if missing:
        raise ValueError("Every criterion pair needs a judgment before weights can be calculated.")

    matrix = [[1.0] * n for _ in range(n)]
    for (i, j), (who, magnitude) in pair_comparisons.items():
        if (i, j) not in expected_pairs:
            raise ValueError(f"Invalid criterion pair: {(i, j)}")
        if who not in (1, 2):
            raise ValueError("The more-important choice must be 1 or 2.")
        try:
            numeric_magnitude = float(magnitude)
        except (TypeError, ValueError):
            raise ValueError("AHP intensity must be one of 1, 3, 5, 7, or 9.")
        if not numeric_magnitude.is_integer() or int(numeric_magnitude) not in SAATY_SCALE:
            raise ValueError("AHP intensity must be one of 1, 3, 5, 7, or 9.")
        magnitude = int(numeric_magnitude)

        value = float(magnitude) if who == 1 else 1.0 / magnitude
        matrix[i][j] = value
        matrix[j][i] = 1.0 / value

    geometric_means = [math.prod(row) ** (1.0 / n) for row in matrix]
    total = sum(geometric_means)
    weights = [value / total for value in geometric_means]

    weighted_sum = [sum(matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
    lambda_max = sum(weighted_sum[i] / weights[i] for i in range(n)) / n
    consistency_index = (lambda_max - n) / (n - 1)
    random_index = RI.get(n, 1.45)
    consistency_ratio = consistency_index / random_index if random_index > 0 else 0.0

    return {
        "criteria": active_criteria,
        "matrix": matrix,
        "weights": weights,
        "lambda_max": lambda_max,
        "CI": consistency_index,
        "CR": consistency_ratio,
        "is_consistent": consistency_ratio < 0.10,
    }


def collect_pairwise_comparisons(criteria):
    """Prompt for every AHP judgment; never silently supply default weights."""
    comparisons = {}
    print("For each pair, select which criterion is more important and the intensity.")
    print("Scale: 1 = equal, 3 = moderate, 5 = strong, 7 = very strong, 9 = extreme.")
    for i in range(len(criteria)):
        for j in range(i + 1, len(criteria)):
            print(f"\n{criteria[i]} vs {criteria[j]}")
            while True:
                who_text = input(f"More important (1 = {criteria[i]}, 2 = {criteria[j]}): ").strip()
                if who_text in ("1", "2"):
                    who = int(who_text)
                    break
                print("Enter 1 or 2.")
            while True:
                intensity_text = input("Intensity (1, 3, 5, 7, or 9): ").strip()
                if intensity_text in {str(value) for value in SAATY_SCALE}:
                    magnitude = int(intensity_text)
                    break
                print("Choose one of 1, 3, 5, 7, or 9.")
            comparisons[(i, j)] = (who, magnitude)
    return comparisons


def print_ahp_results(result):
    criteria = result["criteria"]
    matrix = result["matrix"]
    print("\nPairwise matrix")
    print(f"{'':18}" + "".join(f"{name[:12]:>14}" for name in criteria))
    for name, row in zip(criteria, matrix):
        print(f"{name:<18}" + "".join(f"{value:>14.3f}" for value in row))
    print("\nAHP weights")
    for name, weight in zip(criteria, result["weights"]):
        print(f"{name:<18}{weight * 100:6.1f}%")
    print(f"lambda_max = {result['lambda_max']:.4f}")
    print(f"CI         = {result['CI']:.4f}")
    print(f"CR         = {result['CR']:.4f}")
    print("Consistency: ACCEPTABLE (CR < 0.10)" if result["is_consistent"] else "Consistency: TOO HIGH - revise the comparisons")


def main():
    comparisons = collect_pairwise_comparisons(DEFAULT_CRITERIA)
    print_ahp_results(calculate_ahp(comparisons, DEFAULT_CRITERIA))


if __name__ == "__main__":
    main()
