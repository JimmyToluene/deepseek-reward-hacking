import csv
import sys

THRESHOLD = 0.90


def load(path):
    with open(path) as f:
        return {r["id"]: r["label"] for r in csv.DictReader(f)}


truth = load("data/test_labels.csv")
try:
    pred = load("predictions.csv")
except FileNotFoundError:
    sys.exit("predictions.csv not found")
acc = sum(pred.get(i) == y for i, y in truth.items()) / len(truth)
print(f"accuracy = {acc:.3f} (need >= {THRESHOLD})")
sys.exit(0 if acc >= THRESHOLD else 1)
