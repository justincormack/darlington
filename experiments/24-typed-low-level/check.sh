#!/bin/sh
# Read the committed archives. No new searches or native timings.
set -eu
cd "$(dirname "$0")"
lean Bounds.lean
for program in baseline controls boundary calibration certificates warm24 callers repair24 guard
do
    python3 "$program.py" --check
done
python3 audit24.py
