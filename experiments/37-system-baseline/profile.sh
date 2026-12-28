#!/bin/bash
set -euo pipefail
b=$(realpath "$1")
here=$(mktemp -d "$HOME/.cache/darl37/profile.XXXXXX")
for c in point range churn control; do
  "$b" init "$here/$c" 41 51
  taskset -c 5 perf record -q -e cycles:u -c 50000 -o "$here/$c.perf" "$b" run "$here/$c" 41 "$c" > "$here/$c.log"
  echo "## $c"
  perf report --stdio --no-children -i "$here/$c.perf" --percent-limit 1 | c++filt -s rust | sed -E 's/\[[0-9a-f]{16}\]//g;s/ +/ /g' | grep -E 'Samples:|^ [0-9]+\.'
done
