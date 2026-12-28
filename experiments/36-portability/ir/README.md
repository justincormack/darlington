# 36.4 · Lowering pilot

**Keep the pilot out of worker packets.** The [CLIF writer and neutral direct-call example](clif/README.md) can be supplied independently. One author implemented all four diagnostics, inspecting CLIF output first. This exercise tests feasibility and exposes differences in lowering. It supplies no matched estimates of author productivity, machine proof or speed.

## Reproduce

Run `./diagnostic/run.sh` on the registered AMD64 machine with both Rust targets installed. The script builds the writer, checks four rejected inputs, links static executables, runs AMD64 natively and Arm64 via `qemu-aarch64 -cpu cortex-a53`, and compares new observations against the retained [smoke log](diagnostic/results/smoke.txt), [symbol sizes](diagnostic/results/sizes.txt), [rejections](diagnostic/results/rejections.txt) and [artifact hashes](diagnostic/results/outputs.sha256). The optional `--record` overwrites these references. [Inputs](diagnostic/results/inputs.sha256) include generated controls and the local writer executable, whose build paths can vary. Objects, binaries, bitcode and replay outputs are regenerated in `diagnostic/build/`. The retained [disassemblies](diagnostic/results/) are from relocatable objects. For these leaf probes, no external helper survives. There was no comparison of disassembly against the loader's memory.

All 14 baseline builds and six exploratory builds passed. Each executable ran the same [C oracle](diagnostic/oracle.c), with a 128-bit reference, explicit leading-zero loop, edge operands and deterministic generated data. The common unsigned 64-bit interface is as follows.

| Entry | Contract | Calls per build |
|---|---|---:|
| adc64(x,y,c,out) | c in {0,1}. Store low word of x+y+c, return carry | 10,368 |
| hi64(x,y) | High word of x times y | 5,184 |
| lz64(x) | Count leading zeros including 64 for zero | 72 |
| mix64(x,y) | hi64(x,y) + lz64(y) modulo 2⁶⁴ | 5,184 |
| words64(out,a,b,n,c) | n little-endian words of a+b+c, return carry including c when n=0 | 1,586 |

The loop uses aligned accessible spans whose byte lengths fit signed pointer offsets. Inputs are disjoint and output is disjoint or equal to a. Tests cover n from 0 to 65, including null zero trips, long carry propagation and unchanged suffixes and inputs. No guard pages, ABI fault injection or induction here. This probe omits unequal lengths and the principal client's validation and commit logic.

## What changed in lowering

The [version log](diagnostic/results/versions.txt) and [build script](diagnostic/run.sh) pin the tools and flags used. Target triples are x86_64-unknown-linux-gnu and aarch64-unknown-linux-gnu. The ELF C ABI is SysV AMD64 or AAPCS64 with one result register. No per-target source adaptations were needed in A–C.

* [A](diagnostic/probe.rs) uses Rust 1.99.1 with LLVM 23.1.1, opt-level 3, abort, static relocation and x86-64 or generic CPU. The inline helper and the calls in mix64 disappeared.
* [B](diagnostic/probe.ll) uses LLVM 19.1.7 opaque pointers, unsigned overflow intrinsics, i128 product, defined-zero ctlz and explicit SSA. A reduced `function(instcombine,simplifycfg)` pipeline and a full `default<O3>` pipeline feed the same optimizing `llc-19 -O3`. Comparing A and B confounds source with LLVM version.
* [C](diagnostic/probe.clif) uses the pinned 0.139.1 reader, verifier and native backends with default ISA features. The generated InstBuilder source in `clif/target/debug/build/cranelift-codegen-*/out/inst_builder.rs` documents umulhi, clz and uadd_overflow_cin. The latter accepts a byte flag. On this domain the i64 input's low byte is already 0 or 1. `speed` and `speed_and_size` gave byte-identical objects on each target.
* D uses separate [AMD64](diagnostic/x86_64.S) and [Arm64](diagnostic/aarch64.S) sources. GCC drives GNU as and static linking for all executable tests.

Bytes per symbol exclude inter-symbol alignment and the harness. Each pair gives AMD64 / Arm64.

| Lowering | adc64 | words64 | Loop observations |
|---|---:|---:|---|
| A | 21 / 24 | 121 / 48 | AMD64 unrolls by two with an odd tail. Arm64 uses post-increment loads and stores. |
| B reduced | 21 / 24 | 53 / 48 | One word per trip. AMD64 uses scaled addresses and a memory add, Arm64 post-increments. |
| B full | 21 / 24 | 121 / 48 | AMD64 unrolls like A. Arm64 changes loop scheduling and uses subs and b.ne. |
| C none | 25 / 28 | 63 / 64 | Multiplies index by eight explicitly on both targets. |
| C speed | 25 / 28 | 59 / 56 | Folds scale into the three addresses, keeps a top test and back jump. |
| D | 14 / 20 | 38 / 40 | AMD64 uses inc and dec to keep CF. Arm64 uses sub and cbnz to keep C. |

**Carry.** In the initial A and B sources two overflowing additions consume a full word c. Both materialize carry with two setb and or on AMD64, or cset and csinc after two adds on Arm64. The AMD64 unrolled loops select adc on the second word, reconstructing CF between words. C selects neg, adc and setb on AMD64 and uxtb, cmp, adcs and cset on Arm64. It still restores flags from a byte every trip. D alone keeps carry in flags across the loop branch.

After observing this difference, the script generated exploratory A/B controls using `c & 1` at each addition. The mask preserves the specified domain. Both compilers then selected `bt` and `adc` on AMD64, plus `and`, `cmp` and `adcs` on Arm64, even for reduced B. AMD64 adc64 fell to 17 bytes and words64 to 47 for [reduced B](diagnostic/results/x86_64-reduced-bit.txt) or 106 for [A](diagnostic/results/x86_64-rust-bit.txt) and [full B](diagnostic/results/x86_64-full-bit.txt). The latter two carry flags within each unrolled pair. Arm64 sizes stayed at 24 and 48, including a mask per iteration. The representation of the input bit affected selection independently of the amount of optimization.

**Multiply and length.** All paths select mul with its implicit register pair on AMD64 and umulh on Arm64, in isolation and inside mix64. All Arm64 paths use clz. On AMD64, B branches around bsr for zero and C and D use a conditional move. Rust preloads 127 into the bsr destination and XORs the result with 63. Returning 64 for zero in this sequence relies on bsr preserving the old destination there. The native tests passed, but an ISA proof would have to address that assumption. No native lzcnt feature was requested.

**Frames and calls.** No temporary spills were visible in the probes. C saves and restores rbp in every AMD64 leaf, adding eight instruction bytes and one stack word. Its Arm64 leaves use no frame. The separate [writer demo](clif/demo.clif) exercises a real direct call on each target, including R_X86_64_PLT32 and R_AARCH64_CALL26 relocations. Both executables passed. The callers reserve 24 bytes on AMD64 and 32 bytes on Arm64 for frame and saved registers, excluding any return address pushed by a call and the callee frame.

## Pilot effort and failures

One session, 28 December 2026 UTC. Approximate boundaries include reading, concurrent builds, unsuccessful attempts and coordination. Costs apply to pilot setup and evaluation only.

| Interval | Work |
|---|---|
| 12:59:30–13:01:00 | Access, pinned writer and direct-call smoke. The writer is 67 Rust lines plus manifest and lock. |
| 13:01:00–13:02:23 | Author notes and diagnostic sources, 46 Rust lines, 69 LLVM, 54 CLIF and 59 + 45 assembly including blanks. |
| 13:02:23–13:03:47 | Common oracle, driver, direct-call and rejection checks, initial inspection. |
| 13:03:47–13:05:21 | Cold rebuild, one-bit controls, script audit, correction and exact replay. |
| 13:05:21–13:07:00 | Review, evidence write-up and handoff. Approximate inclusive total 7½ agent-minutes. |

The [initial dependency build](diagnostic/results/initial-build.txt) with a placeholder main took 19.37 s elapsed and 38.94 s CPU. Building the finished writer incrementally took 0.21 s. A separate [clean build](diagnostic/results/writer-cost.txt) with cached crates took 15.07 s and 38.34 s CPU and reproduced both speed objects. Both long builds overlapped other work. [Recorded build costs](diagnostic/results/build-cost.txt) sum to approximately 0.29 s elapsed for lowering and assembly, 0.09 s for compiling the oracle and 0.71 s for the 22 links including the demo C source. Separate rounded child CPU totals are 0.20, 0.07 and 0.61 s. These are one run at centisecond resolution. Zero means below resolution. QEMU was used only for functional checks.

An initial text example failed because iadd_imm is a builder method. It was replaced by iconst and iadd. The C oracle initially failed -Werror on a signed sentinel, corrected with an unsigned cast. The first exploratory full-bit script tested the suffixed name against “full” and accidentally repeated the reduced pipeline. The corrected driver tests the level alone and rejects identical reduced and full bitcode. All observations were regenerated, then a separate replay matched object, bitcode and executable identities. The baseline was unaffected.
