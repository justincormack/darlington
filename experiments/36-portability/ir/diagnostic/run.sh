#!/bin/bash
# Regenerate linked tests, disassemblies, symbol sizes and checksums.
set -euo pipefail
cd "$(dirname "$0")"
out=build/replay
if [[ ${1:-} == --record ]]; then
    out=results
fi
mkdir -p "$out"
export LC_ALL=C
clif=../clif/target/debug/clif36
cargo build --locked --manifest-path ../clif/Cargo.toml
{
    cargo --version
    rustc -vV
    opt-19 --version
    llc-19 --version | head -n 4
    qemu-aarch64 --version
    for arch in x86_64 aarch64; do
        for tool in gcc objdump as ld; do
            "$arch-linux-gnu-$tool" --version | head -n 1
        done
    done
} > "$out"/versions.txt
sha256sum run.sh oracle.c x86_64.S aarch64.S probe.{clif,rs,ll} ../clif/{Cargo.toml,Cargo.lock,src/main.rs,demo.c,demo.clif} "$clif" > "$out"/inputs.sha256

echo 'arch arm adc64 hi64 lz64 mix64 words64' > "$out"/sizes.txt
: > "$out"/smoke.txt
: > "$out"/outputs.sha256
: > "$out"/build-cost.txt
measure() {
    local name=$1
    shift
    /usr/bin/time -a -o "$out"/build-cost.txt -f "$arch $name real=%e user=%U sys=%S" "$@"
}
# Exploratory control under the same one-bit carry precondition.
sed 's/overflowing_add(c)/overflowing_add(c \& 1)/' probe.rs > build/bit.rs
sed '/%sc =/i\    %bit = and i64 %c, 1
s/(i64 %s, i64 %c)/(i64 %s, i64 %bit)/' probe.ll > build/bit.ll
sha256sum build/bit.{rs,ll} >> "$out"/inputs.sha256

# Reader and wrapper checks, independent of the generated worker.
sed 's/iadd v0, v2/iadd_imm v0, 1/' ../clif/demo.clif > build/bad-imm.clif
sed 's/%inc sig0/%other sig0/' ../clif/demo.clif > build/bad-callee.clif
sed 's/sig0 = (i64)/sig0 = (i32)/' ../clif/demo.clif > build/bad-sig.clif
sed 's/ system_v/ fast/g' ../clif/demo.clif > build/bad-abi.clif
: > "$out"/rejections.txt
for bad in abi callee imm sig; do
    if "$clif" x86_64 speed "build/bad-$bad.clif" build/bad.o 2>> "$out"/rejections.txt; then
        echo "unexpected acceptance of $bad" >&2
        exit 1
    fi
done

for arch in x86_64 aarch64; do
    triple="$arch-unknown-linux-gnu"
    target="$arch-linux-gnu"
    cpu=generic
    run=()
    if [[ $arch == x86_64 ]]; then
        cpu=x86-64
    else
        run=(qemu-aarch64 -cpu cortex-a53)
    fi
    base=build/$arch
    measure demo "$clif" "$arch" speed ../clif/demo.clif "$base-demo.o"
    measure link-demo "$target-gcc" -static -no-pie -o "$base-demo" ../clif/demo.c "$base-demo.o"
    sha256sum "$base-demo.o" "$base-demo" >> "$out"/outputs.sha256
    "$target-objdump" -dr "$base-demo.o" > "$out/$arch-demo.txt"
    "${run[@]}" "$base-demo"
    echo "$arch demo direct call ok" >> "$out"/smoke.txt
    measure oracle "$target-gcc" -O2 -Wall -Wextra -Werror -c oracle.c -o "$base-oracle.o"
    for source in probe build/bit; do
        suffix=
        [[ $source == build/bit ]] && suffix=-bit
        measure "rust$suffix" rustc --edition 2021 --target "$triple" --crate-type lib --emit=obj -C opt-level=3 -C panic=abort -C target-cpu="$cpu" -C relocation-model=static "$source.rs" -o "$base-rust$suffix.o"
        for level in reduced full; do
            passes='function(instcombine,simplifycfg)'
            [[ $level == full ]] && passes='default<O3>'
            measure "opt-$level$suffix" opt-19 -mtriple="$triple" -mcpu="$cpu" -passes="$passes" "$source.ll" -o "$base-$level$suffix.bc"
            measure "llc-$level$suffix" llc-19 -mtriple="$triple" -mcpu="$cpu" -O3 -relocation-model=static -filetype=obj "$base-$level$suffix.bc" -o "$base-$level$suffix.o"
            sha256sum "$base-$level$suffix.bc" >> "$out"/outputs.sha256
        done
    done
    if cmp -s "$base-reduced.bc" "$base-full.bc" || cmp -s "$base-reduced-bit.bc" "$base-full-bit.bc"; then
        echo "expected different bitcode after opt" >&2
        exit 1
    fi
    for level in none speed speed_and_size; do
        measure "$level" "$clif" "$arch" "$level" probe.clif "$base-$level.o"
    done
    measure asm "$target-gcc" -c "$arch.S" -o "$base-asm.o"
    sha256sum "$base-oracle.o" >> "$out"/outputs.sha256
    for arm in rust reduced full none speed speed_and_size asm rust-bit reduced-bit full-bit; do
        binary="$base-$arm"
        measure "link-$arm" "$target-gcc" -static -no-pie -o "$binary" "$base-oracle.o" "$binary.o"
        sha256sum "$binary.o" "$binary" >> "$out"/outputs.sha256
        "$target-objdump" -dr "$binary.o" | sed 's/[[:blank:]]*$//' > "$out/$arch-$arm.txt"
        "$target-nm" -S -t d "$binary.o" | awk -v a="$arch" -v b="$arm" '
            $3=="T" {s[$4]=$2+0}
            END {print a,b,s["adc64"],s["hi64"],s["lz64"],s["mix64"],s["words64"]}' >> "$out"/sizes.txt
        printf '%s %s ' "$arch" "$arm" >> "$out"/smoke.txt
        "${run[@]}" "$binary" >> "$out"/smoke.txt
    done
done
cat "$out"/{smoke,sizes}.txt

if [[ $out != results ]]; then
    for file in smoke.txt sizes.txt rejections.txt outputs.sha256; do
        diff -u "results/$file" "$out/$file"
    done
fi
