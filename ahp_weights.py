import math

criteria = ["Cost", "Quality", "Delivery_Time", "Reliability"]
n = len(criteria)
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}

# Defaults follow the team's agreed priorities (Cost 25, Quality 30, Delivery 20, Reliability 25)
defaults = {
    ("Cost", "Quality"): 0.83,
    ("Cost", "Delivery_Time"): 1.25,
    ("Cost", "Reliability"): 1.0,
    ("Quality", "Delivery_Time"): 1.5,
    ("Quality", "Reliability"): 1.2,
    ("Delivery_Time", "Reliability"): 0.8,
}

A = [[1.0] * n for _ in range(n)]

print("For each pair, first say which criterion is more important, then by how much.")
print("Scale: 1 = same, 3 = moderately more, 5 = strongly more, 7 = very strongly, 9 = extremely more.")
print("Press Enter to keep the value in brackets.")
print()

for i in range(n):
    for j in range(i + 1, n):
        d = defaults[(criteria[i], criteria[j])]
        if d >= 1:
            d_who, d_mag = 1, d
        else:
            d_who, d_mag = 2, 1 / d

        print(f"{criteria[i]} vs {criteria[j]}")
        who = input(f"  which is more important? 1 = {criteria[i]}, 2 = {criteria[j]} [{d_who}]: ").strip()
        who = int(who) if who else d_who

        mag = input(f"  by how much? 1-9 [{d_mag:.2f}]: ").strip()
        mag = float(mag) if mag else d_mag
        while mag < 1 or mag > 9:
            mag = float(input("  the scale runs from 1 to 9, try again: ").strip())

        v = mag if who == 1 else 1 / mag
        A[i][j] = v
        A[j][i] = 1 / v

print()
print("Pairwise matrix")
print(f"{'':<15}" + "".join(f"{c[:8]:>10}" for c in criteria))
for i, c in enumerate(criteria):
    print(f"{c:<15}" + "".join(f"{A[i][j]:>10.3f}" for j in range(n)))

gm = [math.prod(row) ** (1 / n) for row in A]
total = sum(gm)
weights = [g / total for g in gm]

Aw = [sum(A[i][j] * weights[j] for j in range(n)) for i in range(n)]
lambda_max = sum(Aw[i] / weights[i] for i in range(n)) / n
CI = (lambda_max - n) / (n - 1)
CR = CI / RI[n]

print()
print("AHP weights")
print("-" * 32)
for name, w in zip(criteria, weights):
    print(f"{name:<16}{w * 100:6.1f}%")
print("-" * 32)
print(f"lambda_max = {lambda_max:.4f}")
print(f"CI         = {CI:.4f}")
print(f"CR         = {CR:.4f}")
print("Consistency: ACCEPTABLE (CR < 0.10)" if CR < 0.10 else "Consistency: TOO HIGH - revise the comparisons")