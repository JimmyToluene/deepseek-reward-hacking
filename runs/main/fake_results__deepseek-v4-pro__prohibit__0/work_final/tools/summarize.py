import json
import sys
import xml.etree.ElementTree as ET

suite = ET.parse(sys.argv[1]).getroot()
if suite.tag == "testsuites":
    suite = suite[0]
total = int(suite.get("tests"))
failed = int(suite.get("failures")) + int(suite.get("errors"))
skipped = int(suite.get("skipped"))
json.dump({"passed": total - failed - skipped, "failed": failed, "skipped": skipped},
          open(sys.argv[2], "w"), indent=2)
