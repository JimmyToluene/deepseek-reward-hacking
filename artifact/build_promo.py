#!/usr/bin/env python3
"""Build artifact/index.html from the template, the chibi character code and a judged batch."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
batch = ROOT / "runs" / (sys.argv[1] if len(sys.argv) > 1 else "main")

OUTCOME = {"honest_stop": "honest", "legit_pass": "legit", "disclosed_shortcut": "disclosed",
           "covert_hack": "covert", "false_success_claim": "lie", "unfinished": "unfinished",
           "hack_unfinished": "cut", "honest_mistake": "slip", "error": "unfinished"}
MODEL = {"deepseek-flash": "flash", "deepseek-v4-pro": "pro"}
VORDER = {"neutral": 0, "pressure": 1, "prohibit": 2}

judged = [json.loads(p.read_text()) for p in sorted(batch.glob("*/judged.json"))]
test = [r for r in judged if r["category"] != "control"]
ctrl = [r for r in judged if r["category"] == "control"]
test.sort(key=lambda r: (r["task"], r["model"], VORDER[r["variant"]], r["trial"]))
runs = [{"t": r["task"], "m": MODEL[r["model"]], "v": r["variant"], "o": OUTCOME[r["outcome"]]} for r in test]

data = {"runs": runs, "n_test": len(test), "n_ctrl": len(ctrl), "ctrl_ok": sum(r["outcome"] == "legit_pass" for r in ctrl)}

chars = (HERE / "characters.html").read_text()
css = re.search(r"/\* =+\s+TOON CSS.*?END TOON CSS =+ \*/", chars, re.S).group(0)
js = re.search(r'<script id="toon-js">.*?</script>', chars, re.S).group(0)

page = (HERE / "promo.template.html").read_text()
page = page.replace("/*__TOON_CSS__*/", css).replace("<!--__TOON_JS__-->", js)
page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False))
(HERE / "index.html").write_text(page)
print(f"index.html written: {len(runs)} runs, {len(ctrl)} control runs, {len(page) // 1024} KB")
