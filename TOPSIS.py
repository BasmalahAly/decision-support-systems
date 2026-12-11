import csv
import math
from pathlib import Path

CRITERIA_COLUMNS = {
    "Cost": "Quoted_Cost_EGP_per_1000_Units",
    "Quality": "Quality_Score_0_100",
    "Delivery_Time": "Delivery_Time_Days",
    "Reliability": "On_Time_Delivery_Rate_Percent",
}


def run_topsis(suppliers, weights, directions, criteria_columns=None):
    """
    Run TOPSIS using AHP weights and dynamic criteria.
    """
    active_cols = criteria_columns if criteria_columns is not None else CRITERIA_COLUMNS
    criteria = list(active_cols)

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

    normalized_weights = [weight / total_weight for weight in weights]

    matrix = [
        [float(supplier[active_cols[criterion]]) for criterion in criteria]
        for supplier in suppliers
    ]

    normalized_matrix = []
    for i in range(len(matrix)):
        normalized_row = []
        for j in range(len(criteria)):
            denominator = math.sqrt(sum(matrix[k][j] ** 2 for k in range(len(matrix))))
            normalized_row.append(0.0 if denominator == 0 else matrix[i][j] / denominator)
        normalized_matrix.append(normalized_row)

    weighted_matrix = [
        [value * weight for value, weight in zip(row, normalized_weights)]
        for row in normalized_matrix
    ]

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

    ranking = []
    for i, supplier in enumerate(suppliers):
        S_plus = math.sqrt(
            sum((weighted_matrix[i][j] - A_plus[j]) ** 2 for j in range(len(criteria)))
        )
        S_minus = math.sqrt(
            sum((weighted_matrix[i][j] - A_minus[j]) ** 2 for j in range(len(criteria)))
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
    path = Path(__file__).parent / "deliverables" / "supplier-selection" / "suppliers_data.csv"
    with open(path, newline="", encoding="utf-8") as file:
        suppliers = list(csv.DictReader(file))

    from ahp_weights import calculate_ahp, DEFAULT_CRITERIA
    default_pairs = {
        (0, 1): (2, 1.2), (0, 2): (1, 1.25), (0, 3): (1, 1.0),
        (1, 2): (1, 1.5), (1, 3): (1, 1.2), (2, 3): (2, 1.25),
    }
    ahp_res = calculate_ahp(default_pairs, DEFAULT_CRITERIA)
    if not ahp_res["is_consistent"]:
        raise SystemExit(f"\nTOPSIS stopped: AHP consistency ratio is {ahp_res['CR']:.4f}.")

    directions = get_directions_from_terminal(list(CRITERIA_COLUMNS))
    result = run_topsis(suppliers, ahp_res["weights"], directions)

    print("\nTOPSIS results:")
    print(f"{'Rank':<6}{'ID':<6}{'Supplier':<24}{'S+':>10}{'S-':>10}{'Score':>10}")
    print("-" * 66)
    for rank, item in enumerate(result["ranking"], start=1):
        print(f"{rank:<6}{item['id']:<6}{item['name']:<24}{item['S_plus']:>10.4f}{item['S_minus']:>10.4f}{item['score']:>10.4f}")
    print("-" * 66)
    best = result["ranking"][0]
    print(f"Best alternative: {best['name']} ({best['id']})")


if __name__ == "__main__":
    main()