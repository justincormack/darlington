#!/bin/bash
set -eu
W=$PWD/../../.lake/rust13
mkdir -p "$W"
if ! test -e "$W/src"; then
    git clone https://github.com/pelikan-io/pelikan.git "$W/src"
    git -C "$W/src" checkout --detach cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8
fi
cd "$W/src"
test "$(git rev-parse HEAD)" = cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8
cargo +1.99.1 fetch --locked --target x86_64-unknown-linux-gnu
