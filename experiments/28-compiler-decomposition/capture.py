#!/usr/bin/python3
"""Preserve rustc caller objects before its link step cleans its temporary directory."""

import shutil, sys, json
from pathlib import Path

args = ["cc"]
for arg in sys.argv[1:]:
    p = Path(arg)
    if arg.endswith(".o"):
        dst = "saved-" + p.name
        shutil.copyfile(p, dst)
        arg = dst
    elif arg.endswith("libengine.rlib"):
        arg = "kernel.o"
    elif arg.endswith("raw-dylibs"):
        arg = "."
    args.append(arg)
Path("link.json").write_text(json.dumps(args))
