#!/bin/bash
set -eu
cd "$(dirname "$0")"
sed '/^norm35:/,$d' ../pilot/sum.S > second.S
cat newnorm.S >> second.S
sed -n '/^.size norm35/,$p' ../pilot/sum.S >> second.S
gcc -DEDITED -c second.S -o second.o
gcc -O2 -no-pie second.o ../pilot/driver.c -o second
PYTHONPATH=../pilot ../../../.lake/e35env/bin/python ../pilot/prove.py second > second.json
../machine/decode.py second add35 norm35 sum35 > second.decode
