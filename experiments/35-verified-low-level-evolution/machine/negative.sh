#!/bin/bash
# After smoke.sh. Never execute the modified files.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "${KRAKEN35:-/tmp/kraken35}"
export KRAKEN35="$PWD"
python3 - <<'PY'
from pathlib import Path
data = Path("sample").read_bytes()
section = Path("section.bin").read_bytes()
if data.count(section) != 1:
    raise ValueError("ambiguous section")
for name, offset, byte in [("middle", 2, 3), ("unsupported", 8, 0xf3)]:
    copy = bytearray(data)
    copy[data.index(section)+offset] = byte
    Path(name).write_bytes(copy)
PY
for name in middle unsupported; do
    if python3 "$here"/decode.py "$name" caller35 add35 > "$name.txt" 2>&1; then
        exit 1
    fi
    head -1 "$name.txt"
done
grep 'control flow outside instruction starts' middle.txt
grep 'unsupported or truncated encoding' unsupported.txt
