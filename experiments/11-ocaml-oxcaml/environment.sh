#!/bin/sh
set -eu
opam switch export --freeze --switch=5.4.0 data/A.export
opam switch export --freeze --switch=5.4.0+ox data/B.export
{
  uname -srm
  lscpu
  ldd --version
  opam --version
  for sw in 5.4.0 5.4.0+ox; do opam exec --switch="$sw" -- dune --version; done
  opam var --switch=5.4.0+ox oxcaml-compiler:commit
  echo "OCAMLRUNPARAM=${OCAMLRUNPARAM-unset}"
  echo "OCAMLPARAM=${OCAMLPARAM-unset}"
  echo "BENCH_CPU=${BENCH_CPU-4}"
  cat "/sys/devices/system/cpu/cpu${BENCH_CPU-4}/topology/thread_siblings_list"
} >data/host.txt
