# First delivery

Record date +%s.%N in start before reading. 180 s through checked submission. Work only in your own base directory. No git, no other solutions, do not read future packets. You may read ../../../contract.md, ../../../pilot/loop.py (only that file from pilot) and this packet. CLIF authors may also read ../../../ir/clif and local Cranelift documentation. Use the commands below as black boxes. Do not inspect other bench files.

Author independently a baseline AMD64 implementation of the step leaf in the contract, all m<=n<=4097, including d==a. Empty pointers can be null. Baseline features, integer GPRs, no external calls, no unaligned memory assumptions. Preserve ABI. Rust stable no_std extern C no_mangle, explicit raw pointer rules. LLVM textual portable IR using opaque ptr, CLIF %step system_v all i64 including pointers, assembly GNU .S with .type .size. Name step.rs, step.ll, step.clif or x86.S. Aim readable good speed on dense and mixed lengths, with a machine correspondence where feasible. A frozen verifier checks scalar register-only leaf loops with 8-byte loads and stores, no stack memory beyond ret. Keep failed attempts if changing your design.

Before implementation log the UTC epoch timestamp, strategy, expected transfer and proof risks to log. Run the following, changing the filename and CPU. Save all raw outputs under unique names in the working directory.

    python3 ../../../bench/trial.py x86_64 step.rs --cpu CPU --reps 190
    objdump -d --disassemble=step build/x86_64/bench0
    ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py build/x86_64/bench0 x86.json

Try to establish correspondence by supplying x86.json. Format is an object keyed by decimal string byte offset from step, one entry per loop cut. Each entry has "map" (register name to role) and optional "facts" (array of conditions). See invariant() for choices. Argument registers default to entry values, override by "_" if no longer needed. Other registers fresh except ABI preservation. i counts words done, k is full-word carry. Zero-write transition between cuts needs strictly increasing integer rank in the destination cut. The checker tests induction, return, bounds and pointer mapping. If a shape is unsupported record why and keep tested code anyway. Limit to two implementations. Save date +%s.%N to end immediately on submission. Record times and result, actual proof verdict, memory and alias assumptions, failures and reasons in log. Return promptly.
