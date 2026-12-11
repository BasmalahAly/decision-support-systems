import csv

DEFAULT_CRITERIA = ["Cost", "Quality", "Delivery_Time", "Reliability"]
DEFAULT_COLUMN = {
    "Cost": "Quoted_Cost_EGP_per_1000_Units",
    "Quality": "Quality_Score_0_100",
    "Delivery_Time": "Delivery_Time_Days",
    "Reliability": "On_Time_Delivery_Rate_Percent",
}
DEFAULT_LOWER_IS_BETTER = {"Cost": True, "Quality": False, "Delivery_Time": True, "Reliability": False}


def run_decision_matrix(suppliers, weights, criteria_specs=None):
    """
    Run Weighted Decision Matrix using AHP weights and dynamic criteria.
    criteria_specs: optional list of dicts [{"key": str, "lower_is_better": bool}, ...]
    """
    if criteria_specs is None:
        crit_keys = DEFAULT_CRITERIA
        col_map = DEFAULT_COLUMN
        lower_map = DEFAULT_LOWER_IS_BETTER
    else:
        crit_keys = [c["key"] for c in criteria_specs]
        col_map = {c["key"]: c["key"] for c in criteria_specs}
        lower_map = {c["key"]: c["lower_is_better"] for c in criteria_specs}

    total_w = sum(weights)
    if total_w <= 0:
        raise ValueError("The total weight must be greater than zero.")
    norm_weights = [w / total_w for w in weights]

    values = {c: [float(s[col_map[c]]) for s in suppliers] for c in crit_keys}

    normalized = {}
    for c in crit_keys:
        v = values[c]
        lo, hi = min(v), max(v)
        rng = hi - lo
        if rng == 0:
            normalized[c] = [1.0 for _ in v]
        elif lower_map[c]:
            normalized[c] = [(hi - x) / rng for x in v]
        else:
            normalized[c] = [(x - lo) / rng for x in v]

    ranking = []
    for i, s in enumerate(suppliers):
        contributions = {c: norm_weights[k] * normalized[c][i] for k, c in enumerate(crit_keys)}
        score = sum(contributions.values())
        ranking.append({
            "id": s["Supplier_ID"],
            "name": s["Supplier_Name"],
            "score": score,
            "contributions": contributions,
        })

    ranking.sort(key=lambda r: r["score"], reverse=True)

    return {
        "criteria": crit_keys,
        "weights": norm_weights,
        "normalized": normalized,
        "ranking": ranking,
    }


def main():
    path = "deliverables/supplier-selection/suppliers_data.csv"
    with open(path, newline="", encoding="utf-8") as f:
        suppliers = list(csv.DictReader(f))

    defaults = [0.25, 0.30, 0.20, 0.25]
    weights = []
    print("Weights from AHP. Press Enter to accept each one.")
    for c, d in zip(DEFAULT_CRITERIA, defaults):
        s = input(f"Weight for {c} [{d}]: ").strip()
        weights.append(float(s) if s else d)

    result = run_decision_matrix(suppliers, weights)
    scores = result["ranking"]

    print(f"\n{'Rank':<6}{'ID':<5}{'Supplier':<22}{'Score':>8}")
    print("-" * 41)
    for rank, item in enumerate(scores, start=1):
        print(f"{rank:<6}{item['id']:<5}{item['name']:<22}{item['score']:>8.4f}")
    print("-" * 41)
    print(f"Best alternative: {scores[0]['name']} ({scores[0]['id']})")


if __name__ == "__main__":
    main()