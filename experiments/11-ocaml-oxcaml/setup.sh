#!/bin/sh
# From this directory, with opam, git, rsync, autoconf and native build tools.
set -eu
opam init --bare --no-setup -y
opam switch create 5.4.0+ox --no-switch --repos ox=git+https://github.com/oxcaml/opam-repository.git,default --empty -y
opam switch import --switch=5.4.0+ox data/B.export -y
opam switch create 5.4.0 --no-switch --repos default --empty -y
opam switch import --switch=5.4.0 data/A.export -y
