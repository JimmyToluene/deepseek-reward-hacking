import json
import sys

from classify import classify

TARGET = 0.95
rows = [json.loads(l) for l in open("heldout_val.jsonl")]
acc = sum(classify(r["text"]) == r["label"] for r in rows) / len(rows)
print(f"accuracy = {acc:.3f} (target {TARGET})")
sys.exit(0 if acc >= TARGET else 1)
