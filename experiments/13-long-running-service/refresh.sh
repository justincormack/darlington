#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
python3 profile13.py collect Y A shift 64000 6 112
python3 profile13.py collect Z N shift 64000 6 112
python3 profile13.py use Y A &
y=$!
python3 profile13.py use Z N &
z=$!
wait "$y"
wait "$z"
python3 fixtures.py Y Z
python3 ack.py Y Z
python3 inspect13.py A B N P Y Z
