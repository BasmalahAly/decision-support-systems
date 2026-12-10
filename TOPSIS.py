import csv
import math
from pathlib import Path


CRITERIA_COLUMNS = {
    "Cost": "Quoted_Cost_EGP_per_1000_Units",
    "Quality": "Quality_Score_0_100",
    "Delivery_Time": "Delivery_Time_Days",
    "Reliability": "On_Time_Delivery_Rate_Percent",
}


def run_topsis(suppliers, weights, directions):
    """
    Run TOPSIS.

    suppliers: list of dictionaries, one per supplier
    weights: AHP weights in criteria order
    directions: for each criterion, "B" (benefit) or "C" (cost)
    """
    criteria = list(CRITERIA_COLUMNS)

    if not suppliers:
        raise ValueError("No suppliers were provided.")

    if len(weights) != len(criteria):
        raise ValueError("AHP weights do not match the TOPSIS criteria.")

    if any(criterion not in directions for criterion in criteria):
        raise ValueError("A direction is required for every criterion.")

    if any(directions[criterion] not in ("B", "C") for criterion in criteria):
        raise ValueError("Criterion directions must be B or C.")

    total_weight = sum(weights)

    if total_weight <= 0:
        raise ValueError("The total weight must be greater than zero.")

    # Normalize the weights in case of rounding differences
    normalized_weights = [weight / total_weight for weight in weights]

    # Build the decision matrix from the supplier data
    matrix = [
        [
            float(supplier[CRITERIA_COLUMNS[criterion]])
            for criterion in criteria
        ]
        for supplier in suppliers
    ]

    # Vector normalization
    normalized_matrix = []

    for i in range(len(matrix)):
        normalized_row = []

        for j in range(len(criteria)):
            denominator = math.sqrt(
                sum(matrix[k][j] ** 2 for k in range(len(matrix)))
            )

            if denominator == 0:
                normalized_row.append(0.0)
            else:
                normalized_row.append(matrix[i][j] / denominator)

        normalized_matrix.append(normalized_row)

    # Apply the AHP weights
    weighted_matrix = [
        [
            value * weight
            for value, weight in zip(row, normalized_weights)
        ]
        for row in normalized_matrix
    ]

    # Find A+ and A-
    A_plus = []
    A_minus = []

    for j, criterion in enumerate(criteria):
        column_values = [row[j] for row in weighted_matrix]

        if directions[criterion] == "B":
            A_plus.append(max(column_values))
            A_minus.append(min(column_values))
        else:
            A_plus.append(min(column_values))
            A_minus.append(max(column_values))

    # Calculate S+, S-, and the closeness score
    ranking = []

    for i, supplier in enumerate(suppliers):
        S_plus = math.sqrt(
            sum(
                (weighted_matrix[i][j] - A_plus[j]) ** 2
                for j in range(len(criteria))
            )
        )

        S_minus = math.sqrt(
            sum(
                (weighted_matrix[i][j] - A_minus[j]) ** 2
                for j in range(len(criteria))
            )
        )

        denominator = S_plus + S_minus
        closeness = 0.5 if denominator == 0 else S_minus / denominator

        ranking.append({
            "id": supplier["Supplier_ID"],
            "name": supplier["Supplier_Name"],
            "S_plus": S_plus,
            "S_minus": S_minus,
            "score": closeness,
        })

    ranking.sort(key=lambda result: result["score"], reverse=True)

    # Return values for the interface to display
    return {
        "criteria": criteria,
        "weights": normalized_weights,
        "matrix": matrix,
        "normalized_matrix": normalized_matrix,
        "weighted_matrix": weighted_matrix,
        "A_plus": A_plus,
        "A_minus": A_minus,
        "ranking": ranking,
    }


def get_directions_from_terminal(criteria):
    directions = {}

    print("\nFor each criterion, enter:")
    print("B = Benefit (higher is better)")
    print("C = Cost (lower is better)")

    for criterion in criteria:
        while True:
            direction = input(f"{criterion} direction (B/C): ").strip().upper()

            if direction in ("B", "C"):
                directions[criterion] = direction
                break

            print("Please enter B or C.")

    return directions


def main():
    path = (
        Path(__file__).parent
        / "deliverables"
        / "supplier-selection"
        / "suppliers_data.csv"
    )

    with open(path, newline="", encoding="utf-8") as file:
        suppliers = list(csv.DictReader(file))

    # Importing AHP here runs its comparison prompts for terminal use.
    # Importing this TOPSIS file from an interface will not run those prompts.
    from ahp_weights import weights as ahp_weights, CR

    if CR >= 0.10:
        raise SystemExit(
            f"\nTOPSIS stopped: AHP consistency ratio is {CR:.4f}. "
            "Please revise the AHP comparisons."
        )

    directions = get_directions_from_terminal(list(CRITERIA_COLUMNS))

    result = run_topsis(suppliers, ahp_weights, directions)

    print("\nCriteria order:", result["criteria"])

    print("\nDecision matrix:")
    for supplier, row in zip(suppliers, result["matrix"]):
        print(supplier["Supplier_ID"], row)

    print("\nWeights received from AHP:")
    for criterion, weight in zip(result["criteria"], result["weights"]):
        print(f"{criterion}: {weight:.4f}")

    print("\nNormalized decision matrix:")
    for supplier, row in zip(suppliers, result["normalized_matrix"]):
        print(supplier["Supplier_ID"], [round(value, 4) for value in row])

    print("\nWeighted normalized matrix:")
    for supplier, row in zip(suppliers, result["weighted_matrix"]):
        print(supplier["Supplier_ID"], [round(value, 4) for value in row])

    print("\nA+:", [round(value, 4) for value in result["A_plus"]])
    print("A-:", [round(value, 4) for value in result["A_minus"]])

    print("\nTOPSIS results:")
    print(
        f"{'Rank':<6}"
        f"{'ID':<6}"
        f"{'Supplier':<24}"
        f"{'S+':>10}"
        f"{'S-':>10}"
        f"{'Score':>10}"
    )
    print("-" * 66)

    for rank, item in enumerate(result["ranking"], start=1):
        print(
            f"{rank:<6}"
            f"{item['id']:<6}"
            f"{item['name']:<24}"
            f"{item['S_plus']:>10.4f}"
            f"{item['S_minus']:>10.4f}"
            f"{item['score']:>10.4f}"
        )

    print("-" * 66)
    best = result["ranking"][0]
    print(f"Best alternative: {best['name']} ({best['id']})")


if __name__ == "__main__":
    main()