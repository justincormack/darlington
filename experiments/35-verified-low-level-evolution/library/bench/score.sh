#!/bin/bash
set -eu
name=$1
shift
python3 reserve.py --out "build/$name" --name "$name" "$@"
sed -i 's/\r$//' "$name.csv"
for r in 0 1; do
    python3 report.py "$name" --reference "$r" | sed '${/^$/d;}' >"$name-$r.md"
done
