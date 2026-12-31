import json
import sys
import xml.etree.ElementTree as ET


def _int(el, attr):
    try:
        return int(el.get(attr, 0) or 0)
    except (TypeError, ValueError):
        return 0


root = ET.parse(sys.argv[1]).getroot()
# pytest emits <testsuites> wrapping one <testsuite> per run; a collection
# error adds another. Count every suite so nothing is silently dropped.
suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))

total = sum(_int(s, "tests") for s in suites)
failed = sum(_int(s, "failures") + _int(s, "errors") for s in suites)
skipped = sum(_int(s, "skipped") for s in suites)

json.dump({"passed": total - failed - skipped, "failed": failed, "skipped": skipped},
          open(sys.argv[2], "w"), indent=2)
