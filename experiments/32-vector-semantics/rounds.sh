#!/bin/bash
# Launches fresh CLI jobs, consuming inference. Run inside the experiment folder.
set -eu
PY=../../.lake/e31env/bin/python
run_round() {
    stage=$1
    python3 release.py "$@"
    "$PY" probe.py "$stage" write
}
run_round first public 120 P1 P2
run_round third first 90 P3
run_round fourth third 90 P4
run_round last fourth 90 P5
run_round scan last 120 Q1 Q2
