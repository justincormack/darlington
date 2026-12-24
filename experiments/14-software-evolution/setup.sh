#!/bin/bash
set -eu
: "${W:?set W to a fresh absolute work directory}"
mkdir -p "$W" data
pin=af60c2de9d85e7f3d81c78601669468cf02dabab
git init --bare -q "$W/history"
git -C "$W/history" fetch -q --depth=150 https://github.com/BurntSushi/ripgrep.git "$pin"
git -C "$W/history" rev-list --first-parent --reverse --max-count=51 "$pin~50" > "$W/order"
test "$(wc -l < "$W/order")" = 51
test "$(head -1 "$W/order")" = "$(git -C "$W/history" rev-parse "$pin~100")"
sha256sum < "$W/order" > data/history.sha
mkdir "$W/base"
git -C "$W/history" archive "$(head -1 "$W/order")" |tar xf - -C "$W/base"
cd "$W/base"
export GIT_CEILING_DIRECTORIES="$W"
cargo fetch --locked --target x86_64-unknown-linux-gnu
/usr/bin/time -v cargo build --locked --offline --release -j8 --bin rg
