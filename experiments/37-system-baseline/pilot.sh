#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for hist in 51 81; do
  /usr/bin/time -o "data/pilot$hist.time" taskset -c 5 python3 client/pair.py "$1" "$2" 41 "$hist" 5 >"data/pilot$hist.csv"
done
