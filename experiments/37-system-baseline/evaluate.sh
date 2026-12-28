#!/bin/bash
# Run from the experiment directory after preparing a clean reference checkout in $1/base.
set -euo pipefail
root=$(realpath "$1")
phase=$2
case $phase in
 evaluation) seed=137093; histories='32591 47521';;
 confirmation) seed=820763; histories='70117 88069';;
 *) exit 2;;
esac
out=data/$phase
mkdir -p "$out"
ref=$root/base/target/release/client37
for patch in workers/*.patch; do
 id=$(basename "$patch" .patch)
 if [[ $phase = confirmation ]] && ! grep -q ",1,$id.patch$" workers/manifest.csv; then continue; fi
 d=$root/test-$id
 cmp "$d/patch-hash" <(sha256sum "$patch" | cut -d' ' -f1)
 bin=$d/target/release/client37
 sha256sum "$bin" | cut -d' ' -f1 > "$out/$id.sha256"
 if [[ $phase = confirmation ]]; then cmp data/evaluation/"$id".sha256 "$out/$id.sha256"; fi
 size "$bin" | tail -1 | awk '{print $1,$2,$3}' > "$out/$id.size"
 for history in $histories; do
   python3 quiet.py "$out/${id}_$history.csv" /usr/bin/time -o "$out/$id-$history.time" -f '%e %U %S %M' taskset -c 5 python3 client/pair.py "$ref" "$bin" "$seed" "$history" 7
 done
done
python3 score.py "$out" > "$out/scores.csv"
cat "$out/scores.csv"
