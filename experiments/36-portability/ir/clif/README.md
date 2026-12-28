# clif36

Build here with `cargo build --locked` (add `--offline` when cached). Tested on Rust 1.99.1. The debug build of this writer suffices, since the worker's optimization level is a separate argument. These commands exercise two symbols, one direct call and C linkage.

```sh
set -e
tmp=$(mktemp -d)
for arch in x86_64 aarch64
do
    target/debug/clif36 "$arch" speed demo.clif "$tmp/$arch.o"
    "$arch-linux-gnu-objdump" -dr "$tmp/$arch.o"
    "$arch-linux-gnu-gcc" -static -no-pie demo.c "$tmp/$arch.o" -o "$tmp/$arch"
done
"$tmp/x86_64"
qemu-aarch64 -cpu cortex-a53 "$tmp/aarch64"
```

The four arguments select architecture, optimization (`speed`, `none` or `speed_and_size`), input, and ELF object output. The writer uses Cranelift 0.139.1 with verification enabled, the default features for `$arch-unknown-linux-gnu`, and no host CPU probing. Use plain function definitions as in demo.clif with explicit `system_v` for both targets (integer C ABI, SysV AMD64 or AAPCS64). Use i64 for pointers and 64-bit words. No signature adapters are provided. The reader accepts trusted CLIF function text. Omit filetest directives. Name each definition `%symbol`. The writer exports all definitions, resolves direct calls within the file by name and checks signatures. Use `colocated` for calls in the same small static image. The CLIF verifier checks IR structure only.

Use unique SSA and block numbers per function. Place declarations before blocks. Pass values to blocks as explicit arguments. Use `iconst.i64` and `iadd` or `icmp` for operations with constants. The Rust builder has some convenience methods (e.g. `iadd_imm`) that are not textual opcodes. For operation types and descriptions inspect `target/debug/build/cranelift-codegen-*/out/inst_builder.rs` after building. For actual opcodes and grammar consult the locked cranelift-codegen-meta and cranelift-reader sources in the Cargo registry.
