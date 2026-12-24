#!/bin/bash
# Run after building N and H. Test processes share loopback ports.
set -eu
export OPENBLAS_NUM_THREADS=1
python3 fixtures.py A B N H
python3 build13.py C patches/nodelay patches/keep
python3 tests13.py N H C
python3 fixtures.py C
