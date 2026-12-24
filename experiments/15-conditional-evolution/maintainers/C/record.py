"""Run manually only after checking that the retained patch is applicable."""
from policy import ROOT, EVIDENCE, properties
import json

record = {"patch": (ROOT / "skip.patch").read_text(),
          "properties": properties(ROOT / "upstream")}
EVIDENCE.write_text(json.dumps(record, indent=2) + "\n")
