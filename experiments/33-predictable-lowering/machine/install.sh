#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 pilot.py
w=../../../.lake/e33
mkdir -p "$w/build/TMbaseR3" "$w/build/TMcarryR3"
cp "$w/machine/transition.o" "$w/build/TMbaseR3/leaf.o"
cp "$w/machine/carry.o" "$w/build/TMcarryR3/leaf.o"
