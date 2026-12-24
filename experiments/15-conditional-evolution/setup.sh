#!/bin/bash
set -euo pipefail
: "${W:?use a fresh absolute work directory}"
mkdir -p "$W" data patches
export GIT_CEILING_DIRECTORIES="$W" RUSTUP_TOOLCHAIN=1.99.1
pin=985394a19edbe878449bff0086c831a46c79e7af
if [ ! -d "$W/history" ]; then
    git init --bare -q "$W/history"
    git -C "$W/history" fetch -q --depth=40 https://github.com/BurntSushi/ripgrep.git "$pin"
fi
git -C "$W/history" rev-list --first-parent --reverse --max-count=31 "$pin" > "$W/order"
test "$(wc -l < "$W/order")" = 31
test "$(head -1 "$W/order")" = 431ea386206da2c9c2f73bd8119345191b679f78
sha256sum < "$W/order" > data/history.sha
mkdir "$W/base"
git -C "$W/history" archive "$(head -1 "$W/order")" |tar xf - -C "$W/base"
cd "$W/base"
cargo fetch --locked --target x86_64-unknown-linux-gnu
cargo build --release --bin rg -j8 --locked --offline
cp target/release/rg "$W/original"
cargo test --workspace --exclude grep-pcre2 --lib --tests -j8 --locked --offline
