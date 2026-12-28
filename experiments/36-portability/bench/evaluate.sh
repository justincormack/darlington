#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
python=../../.lake/e35env/bin/python
group=$1
case $group in
  early|late) taskset -c 4 "$python" bench/reserve.py check "$group" > "results/$group.jsonl" ;;
  transfer|fresh) taskset -c 4 "$python" bench/extensions.py "$group" > "results/$group.jsonl" ;;
  *) exit 2 ;;
esac
taskset -c 4 "$python" bench/replay.py "$group" > "results/$group.replay"
if [ "$group" != fresh ]; then
    "$python" bench/reserve.py time "$group" > "results/$group.csv"
    python3 bench/tables.py "$group"
fi
