import csv

path = "deliverables/supplier-selection/suppliers_data.csv"

criteria = ["Cost", "Quality", "Delivery_Time", "Reliability"]
column = {
    "Cost": "Quoted_Cost_EGP_per_1000_Units",
    "Quality": "Quality_Score_0_100",
    "Delivery_Time": "Delivery_Time_Days",
    "Reliability": "On_Time_Delivery_Rate_Percent",
}
lower_is_better = {"Cost": True, "Quality": False, "Delivery_Time": True, "Reliability": False}

with open(path, newline="", encoding="utf-8") as f:
    suppliers = list(csv.DictReader(f))

defaults = [0.25, 0.30, 0.20, 0.25]
weights = []
print("Weights from AHP. Press Enter to accept each one.")
for c, d in zip(criteria, defaults):
    s = input(f"Weight for {c} [{d}]: ").strip()
    weights.append(float(s) if s else d)

total_w = sum(weights)
weights = [w / total_w for w in weights]

values = {c: [float(s[column[c]]) for s in suppliers] for c in criteria}

normalized = {}
for c in criteria:
    v = values[c]
    lo, hi = min(v), max(v)
    rng = hi - lo
    if rng == 0:
        normalized[c] = [1.0 for _ in v]
    elif lower_is_better[c]:
        normalized[c] = [(hi - x) / rng for x in v]
    else:
        normalized[c] = [(x - lo) / rng for x in v]

scores = []
for i, s in enumerate(suppliers):
    score = sum(weights[k] * normalized[c][i] for k, c in enumerate(criteria))
    scores.append((s["Supplier_ID"], s["Supplier_Name"], score))

scores.sort(key=lambda r: r[2], reverse=True)

print()
print(f"{'Rank':<6}{'ID':<5}{'Supplier':<22}{'Score':>8}")
print("-" * 41)
for rank, (sid, name, score) in enumerate(scores, start=1):
    print(f"{rank:<6}{sid:<5}{name:<22}{score:>8.4f}")
print("-" * 41)
print(f"Best alternative: {scores[0][1]} ({scores[0][0]})")