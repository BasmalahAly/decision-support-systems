import csv
from pathlib import Path

DEFAULT_CRITERIA = ["Cost", "Quality", "Delivery_Time", "Reliability"]
DEFAULT_COLUMN = {
    "Cost": "Quoted_Cost_EGP_per_1000_Units",
    "Quality": "Quality_Score_0_100",
    "Delivery_Time": "Delivery_Time_Days",
    "Reliability": "On_Time_Delivery_Rate_Percent",
}
DEFAULT_LOWER_IS_BETTER = {"Cost": True, "Quality": False, "Delivery_Time": True, "Reliability": False}


def run_decision_matrix(suppliers, weights, criteria_specs=None):
    """Run a min-max weighted decision matrix using caller-supplied AHP weights."""
    if criteria_specs is None:
        criteria = DEFAULT_CRITERIA
        column_map = DEFAULT_COLUMN
        lower_map = DEFAULT_LOWER_IS_BETTER
    else:
        criteria = [item["key"] for item in criteria_specs]
        column_map = {item["key"]: item["key"] for item in criteria_specs}
        lower_map = {item["key"]: item["lower_is_better"] for item in criteria_specs}

    if not suppliers:
        raise ValueError("At least one supplier is required.")
    if len(weights) != len(criteria):
        raise ValueError("The number of AHP weights must match the number of criteria.")
    if any(float(weight) < 0 for weight in weights) or sum(weights) <= 0:
        raise ValueError("AHP weights must be non-negative and have a positive total.")

    total_weight = sum(weights)
    normalized_weights = [float(weight) / total_weight for weight in weights]
    values = {key: [float(row[column_map[key]]) for row in suppliers] for key in criteria}

    normalized = {}
    for key in criteria:
        column = values[key]
        low, high = min(column), max(column)
        spread = high - low
        if spread == 0:
            normalized[key] = [1.0] * len(column)
        elif lower_map[key]:
            normalized[key] = [(high - value) / spread for value in column]
        else:
            normalized[key] = [(value - low) / spread for value in column]

    ranking = []
    for index, supplier in enumerate(suppliers):
        contributions = {
            key: normalized_weights[position] * normalized[key][index]
            for position, key in enumerate(criteria)
        }
        ranking.append({
            "id": supplier["Supplier_ID"],
            "name": supplier["Supplier_Name"],
            "score": sum(contributions.values()),
            "contributions": contributions,
        })
    ranking.sort(key=lambda row: row["score"], reverse=True)
    return {"criteria": criteria, "weights": normalized_weights, "normalized": normalized, "ranking": ranking}


def main():
    from ahp_weights import calculate_ahp, collect_pairwise_comparisons, print_ahp_results

    project_root = Path(__file__).resolve().parent
    data_path = project_root / "deliverables" / "supplier-selection" / "test_suppliers_data.csv"
    with data_path.open(newline="", encoding="utf-8") as file:
        suppliers = list(csv.DictReader(file))

    comparisons = collect_pairwise_comparisons(DEFAULT_CRITERIA)
    ahp_result = calculate_ahp(comparisons, DEFAULT_CRITERIA)
    print_ahp_results(ahp_result)
    if not ahp_result["is_consistent"]:
        raise SystemExit("AHP consistency is above 0.10. Revise the pairwise judgments and run again.")

    result = run_decision_matrix(suppliers, ahp_result["weights"])
    print(f"\n{'Rank':<6}{'ID':<5}{'Supplier':<24}{'Score':>9}")
    print("-" * 44)
    for rank, item in enumerate(result["ranking"], start=1):
        print(f"{rank:<6}{item['id']:<5}{item['name']:<24}{item['score']:>9.4f}")
    print(f"\nBest alternative: {result['ranking'][0]['name']} ({result['ranking'][0]['id']})")


if __name__ == "__main__":
    main()
