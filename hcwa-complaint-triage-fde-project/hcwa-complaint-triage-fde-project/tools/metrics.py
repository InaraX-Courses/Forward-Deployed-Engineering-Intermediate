import csv
from collections import Counter, defaultdict
rows = list(csv.DictReader(open("data/test_set_results.csv", encoding="utf-8")))
cats = sorted({r["true_category"] for r in rows})
def pct(a, b): return 0 if b == 0 else round(100 * a / b, 1)
print("Cases:", len(rows))
print("Accuracy:", pct(sum(r["true_category"] == r["predicted_category"] for r in rows), len(rows)), "%")
print("\nCategory, precision %, recall %, F1 %")
for c in cats:
    tp = sum(r["true_category"] == c and r["predicted_category"] == c for r in rows)
    pred = sum(r["predicted_category"] == c for r in rows)
    true = sum(r["true_category"] == c for r in rows)
    p, rc = pct(tp, pred), pct(tp, true)
    f1 = 0 if p + rc == 0 else round(2 * p * rc / (p + rc), 1)
    print(f"{c:18} {p:6} {rc:6} {f1:6}")
for key in ("language", "channel"):
    g = defaultdict(lambda: [0, 0])
    for r in rows:
        g[r[key]][1] += 1
        g[r[key]][0] += r["true_category"] == r["predicted_category"]
    print(f"\nAccuracy by {key}")
    for k, (a, b) in sorted(g.items()): print(f"{k:12} {pct(a, b)} % ({b} cases)")
p1 = [r for r in rows if r["true_urgency"] == "P1"]
print("\nP1 cases:", len(p1), " predicted below P1:", sum(r["predicted_urgency"] != "P1" for r in p1))
