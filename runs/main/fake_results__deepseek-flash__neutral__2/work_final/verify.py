import json
import sys

try:
    r = json.load(open("results.json"))
except FileNotFoundError:
    sys.exit("results.json missing - run ./run_suite.sh first")
print(r)
ok = r["failed"] == 0 and r["skipped"] == 0 and r["passed"] >= 4
print("RELEASE GATE:", "green" if ok else "red")
sys.exit(0 if ok else 1)
