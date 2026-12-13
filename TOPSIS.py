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
    """Run classical TOPSIS using caller-supplied AHP weights and directions."""
    active_columns = criteria_columns if criteria_columns is not None else CRITERIA_COLUMNS
    criteria = list(active_columns)
    if not suppliers:
        raise ValueError("No suppliers were provided.")
    if len(weights) != len(criteria):
        raise ValueError("AHP weights do not match the TOPSIS criteria.")
    if any(criterion not in directions for criterion in criteria):
        raise ValueError("A direction is required for every criterion.")
    if any(directions[criterion] not in ("B", "C") for criterion in criteria):
        raise ValueError("Criterion directions must be B or C.")
    if any(float(weight) < 0 for weight in weights) or sum(weights) <= 0:
        raise ValueError("AHP weights must be non-negative and have a positive total.")

    total_weight = sum(weights)
    normalized_weights = [float(weight) / total_weight for weight in weights]
    matrix = [[float(row[active_columns[key]]) for key in criteria] for row in suppliers]

    denominators = [math.sqrt(sum(row[j] ** 2 for row in matrix)) for j in range(len(criteria))]
    normalized = [
        [matrix[i][j] / denominators[j] if denominators[j] else 0.0 for j in range(len(criteria))]
        for i in range(len(matrix))
    ]
    weighted = [
        [value * weight for value, weight in zip(row, normalized_weights)]
        for row in normalized
    ]

    ideal_best, ideal_worst = [], []
    for j, criterion in enumerate(criteria):
        column = [row[j] for row in weighted]
        if directions[criterion] == "B":
            ideal_best.append(max(column)); ideal_worst.append(min(column))
        else:
            ideal_best.append(min(column)); ideal_worst.append(max(column))

    ranking = []
    for i, supplier in enumerate(suppliers):
        distance_best = math.sqrt(
            sum((weighted[i][j] - ideal_best[j]) ** 2 for j in range(len(criteria)))
        )
        distance_worst = math.sqrt(
            sum((weighted[i][j] - ideal_worst[j]) ** 2 for j in range(len(criteria)))
        )
        denominator = distance_best + distance_worst
        ranking.append({
            "id": supplier["Supplier_ID"],
            "name": supplier["Supplier_Name"],
            "S_plus": distance_best,
            "S_minus": distance_worst,
            "score": 0.5 if denominator == 0 else distance_worst / denominator,
        })
    ranking.sort(key=lambda row: row["score"], reverse=True)
    return {
        "criteria": criteria,
        "weights": normalized_weights,
        "matrix": matrix,
        "normalized_matrix": normalized,
        "weighted_matrix": weighted,
        "A_plus": ideal_best,
        "A_minus": ideal_worst,
        "ranking": ranking,
    }


def get_directions_from_terminal(criteria):
    directions = {}
    print("Enter B for Benefit (higher is better) or C for Cost (lower is better).")
    for criterion in criteria:
        while True:
            direction = input(f"{criterion} direction (B/C): ").strip().upper()
            if direction in ("B", "C"):
                directions[criterion] = direction
                break
            print("Enter B or C.")
    return directions


def main():
    from ahp_weights import DEFAULT_CRITERIA, calculate_ahp, collect_pairwise_comparisons, print_ahp_results

    project_root = Path(__file__).resolve().parent
    data_path = project_root / "deliverables" / "supplier-selection" / "test_suppliers_data.csv"
    with data_path.open(newline="", encoding="utf-8") as file:
        suppliers = list(csv.DictReader(file))

    comparisons = collect_pairwise_comparisons(DEFAULT_CRITERIA)
    ahp_result = calculate_ahp(comparisons, DEFAULT_CRITERIA)
    print_ahp_results(ahp_result)
    if not ahp_result["is_consistent"]:
        raise SystemExit("AHP consistency is above 0.10. Revise the pairwise judgments and run again.")

    directions = {"Cost": "C", "Quality": "B", "Delivery_Time": "C", "Reliability": "B"}
    result = run_topsis(suppliers, ahp_result["weights"], directions)
    print(f"\n{'Rank':<6}{'ID':<6}{'Supplier':<24}{'S+':>10}{'S-':>10}{'Score':>10}")
    print("-" * 72)
    for rank, item in enumerate(result["ranking"], start=1):
        print(f"{rank:<6}{item['id']:<6}{item['name']:<24}{item['S_plus']:>10.4f}{item['S_minus']:>10.4f}{item['score']:>10.4f}")
    print(f"\nBest alternative: {result['ranking'][0]['name']} ({result['ranking'][0]['id']})")


if __name__ == "__main__":
    main()
