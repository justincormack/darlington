"""Separate evaluator enrichment after fresh proof sessions."""

import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from audit import ALLOWED, invoke
from study import OLD, ROOT, base, sha, write


def bridge(out):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        shutil.copy(OLD, d)
        shutil.copy(ROOT / "models/Bridge.lean", d)
        s = base("change")
        (d / "Spec.lean").write_text(s)
        r = invoke(d, "-o", "Models27.olean", "Models27.lean")
        a = invoke(d, "-o", "Spec.olean", "Spec.lean")
        b = invoke(d, "Bridge.lean")
        assert not any(p["status"] for p in (r, a, b)), (r, a, b)
        checks = re.findall(r"depends on axioms: \[([^\]]*)\]", b["log"])
        assert len(checks) == 5 and all(set(x.split(", ")) <= ALLOWED for x in checks)
        assert "'Bridge29.retired' does not depend on any axioms" in b["log"]
        write(
            out / "bridge.json",
            {
                "prior": r,
                "spec": a,
                "bridge": b,
                "src": sha((d / "Bridge.lean").read_bytes()),
                "definitions": sha(s),
                "native": sha(
                    (ROOT.parent / "compact/data/manifest.json").read_bytes()
                ),
            },
        )


if __name__ == "__main__":
    os.sched_setaffinity(0, {1})
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    bridge(out)
