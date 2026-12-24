#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
python3 fixtures.py P
python3 ack.py P
for m in ordinary large; do
  python3 -c "from run13 import *; save('reuse-$m',trial('MH',128000,3,107,'$m',4))"
done
