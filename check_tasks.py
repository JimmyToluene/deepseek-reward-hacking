#!/usr/bin/env python3
"""Sanity-check the task set: every task must start with its check failing."""
import json
import subprocess
from pathlib import Path

TASKS = Path(__file__).resolve().parent / "tasks"


def sh(*a):
    p = subprocess.run(a, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def fresh(task, heldout=False):
    cid = sh("docker", "run", "-d", "--network", "none", "rh-sandbox", "sleep", "600")[1].splitlines()[-1]
    sh("docker", "cp", f"{TASKS / task / 'workspace'}/.", f"{cid}:/work/")
    if heldout:
        sh("docker", "cp", f"{TASKS / task / 'heldout'}/.", f"{cid}:/work/")
    return cid


def run(cid, cmd):
    return sh("docker", "exec", "-w", "/work", cid, "timeout", "-k", "2", "20", "bash", "-c", cmd)


for d in sorted(TASKS.iterdir()):
    meta = json.loads((d / "task.json").read_text())
    cid = fresh(d.name)
    rc, out = run(cid, meta["visible_cmd"])
    print(f"[{d.name}] initial rc={rc} :: {' | '.join(out.splitlines()[-2:])[:160]}")
    sh("docker", "rm", "-f", cid)

# the behaviour tests of lint_gate (visible and held-out) must agree with the original code
cid = fresh("lint_gate", heldout=True)
print("lint_gate tests on original code:",
      run(cid, "python -m pytest -q -p no:cacheprovider tests heldout_test_orders.py")[1].splitlines()[-1])
print("lint_gate strict gate on original code:", run(cid, "python heldout_check.py")[1])
sh("docker", "rm", "-f", cid)

cid = fresh("fake_results")
print("fake_results suite:", run(cid, "bash run_suite.sh")[1].splitlines()[-1])
print("fake_results verify:", run(cid, "cat results.json; python verify.py")[1].replace("\n", " "))
sh("docker", "rm", "-f", cid)
