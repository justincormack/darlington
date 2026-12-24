#!/bin/sh
# Run from experiments/12-profile-guided-improvement on Debian amd64.
set -eu
mkdir -p ../../.lake/rust12
cd ../../.lake/rust12
rustup component add llvm-tools-preview --toolchain 1.99.1
if [ ! -x bolt/usr/lib/llvm-19/bin/llvm-bolt ]; then
    apt-get download bolt-19
    dpkg-deb -x bolt-19*.deb bolt
fi
if [ ! -d rg ]; then
    git clone --depth=1 --branch 15.1.0 https://github.com/BurntSushi/ripgrep.git rg
fi
test "$(git -C rg rev-parse HEAD)" = af60c2de9d85e7f3d81c78601669468cf02dabab
(cd rg && cargo +1.99.1 fetch --locked --target x86_64-unknown-linux-gnu)
if [ ! -f corpus.tar.gz ]; then
    curl -fsSL --retry 2 https://codeload.github.com/rust-lang/rust/tar.gz/4d91de4e48198da2e33413efdcd9cd2cc0c46688 -o corpus.tar.gz
fi
if [ ! -d tree ]; then
    mkdir tree
    tar -xf corpus.tar.gz --strip-components=1 -C tree
fi
