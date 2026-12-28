# Matched functional edit

Work in assigned directory only. Read this file and ../base implementation sources, maps and their notes for assigned target(s). You can read ../../../contract.md, ../../../pilot/loop.py and for CLIF, ../../../ir/clif only. No git. Start with date +%s.%N to start. 150 s aggregate from first read. Do not read or write sibling solutions or future tasks.

Add a new public operation summing a sequence with a separately supplied initial value. A common adapter validates metadata, calls your new symbol and runs the existing loop. Implement only the required new leaf as a separate file seed.rs, seed.ll, seed.clif, or for assembly x86.S (and arm.S for dual). C ABI u64 seed(u64 *d,const u64 *a,u64 n). Copy exactly n words from a to d then return minimal logical length, 0 for all-zero. Leading zeros allowed. 0<=n<=4096. Disjoint, 8-aligned, valid storage, null possible at n=0. Integer scalar operations, no assembly features above baseline, avoid external calls, no heap. Rust use stable no_std extern C no_mangle and raw pointer precautions. LLVM 19 opaque ptr. CLIF system_v, all i64. Assembly GNU .type .size. Keep step unchanged, no external libraries needed except compiler generated standard memory primitives. Record time and forecast on transfer, arithmetic and code risks in log before editing.

Run benchmark driver and oracle for each required arch. Substitute your own source names. Single only x86_64. Dual run first AMD64 then aarch64, lowering unchanged portable code first, or write a separate arm.S. Save all outputs.

    python3 ../../../bench/trial.py x86_64 ../base/step.rs seed.rs --cpu CPU
    python3 ../../../bench/trial.py aarch64 ../base/step.rs seed.rs --cpu CPU

For assembly use ../base/x86.S x86.S then ../base/arm.S arm.S. Recheck step using ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py build/x86_64/bench0 ../base/x86.json and for dual aarch64 with arm.json if maps exist. Prior proof gaps do not block a tested submission. No automated seed proof required. Inspect emitted seed and log why it meets contract, risks, elapsed checkpoints including actual verification outcomes. At most two implementations, retain failed attempts. Write date +%s.%N to end on submission and return promptly.

The Rust arm retained step.rs on AMD64 and second.rs for Arm64. Use those respective sources and maps. Unresolved step proof is reported separately. For all arms consult your own release log if source names differ.
