# Native bitmap transfer and stack maintenance

[Registration](register.md) · [Frozen builds](manifest.json.gz) · [Linked checks](native.json.gz) · [Endpoint evidence](endpoint.json.gz) · [Fresh audit](audit.json.gz)

**The preferred strategy reversed when the caller asked five queries.** The prefix index paid for construction in every call. It was competitive with scan across all four many-query classes at both placements. Its worst median ratio rose from 1.000 to 1.825 with five queries. Changing workload invalidated the ranking and preserved the correctness conditions. Changing compilation preserved the mathematical statements, but required fresh checks of the actual code, including a different use of stack.

## Scan to prefix index

The [28 inventory](../../28-compiler-decomposition/data/cases.csv) selects b0, the original 27 scan, and p9, independently delivered as bitmap-HD1 attempt 9. Both were frozen under ordinary rustc O3 and the explicit cleanup recipe. The [proof model](../proofs/models/Bitmap.lean) and [native evidence](endpoint.json.gz) have different scopes. Native admission here requires the checked model, a specific scalar endpoint block, the static and sampled stack checks and the C caller suite. Both ordinary workers and both compiler-change builds have the local checks at both pads. b2 and b3 are resource controls only.

| Claim | Scope and evidence |
| --- | --- |
| Functional, Lean | `Bitmap29.batch` gives scan and indexed query order and counts for valid ranges, including the empty bitmap. `scan_index` uses Models27.reuse. `construction`, `entry`, `scratch_size` and `fits` supply the previously assumed index facts. `correction`, `endpoint`, `rank_spec` and `bounded` connect partial words and the result bound. The scan explicitly reduces intermediate arithmetic modulo 2³². See the [clean check](../proofs/data/audit/bitmap.json) and [proof study](../proofs/) for checker costs, failures and assumptions. |
| Local, mechanically checked | [endpoint.py](endpoint.py) matches linked instructions through both endpoint corrections, the 32-bit combination and the store to output j. One b0 path uses 18 matched instructions and p9 uses 21. This counts template instructions across both branch arms. Each recording includes the ELF digest, addresses, bytes and decoded operands. |
| Caller and resources | A worker receives disjoint, element-aligned buffers, valid ordered endpoints, up to 8192 words and 8192 queries, n+1 scratch words with arbitrary initial contents and space for m answers. [E27](../../27-representation-optimisation/driver.c) compares answers to per-bit cumulative counts with read-only inputs, canaries and protected ends. Its [assembly wrapper](../../27-representation-optimisation/abi.s) samples six preserved registers. No allocation or persistent state found in the frozen worker sources. The host advertises AVX2, BMI1, BMI2 and POPCNT. Lowering relies on rustc and LLVM for x86-64-v3. |
| Compilation | SHA-256 binds source, compiler tools, commands, bitcode, kernel.o, caller, shim, linked binary and private probe. The ordinary build emits the object and optimised bitcode together. Explicit recipes use unoptimised A.bc, opt, verifier and llc. The audit also records RIP-relative constant bytes from read-only load segments. Identity alone supplies no arithmetic claim. |

Let p = 64i + r. On little-endian x86-64 with SysV calling convention, assume rdi points to x, rdx to the query array, r8 to output, and the query index j is in range. The templates check both 32-bit endpoint loads, the shift by six, AND with 63, the actual JE targets and the BZHI memory operand at x + 8i. Zero residue branches around the load, including at 64n. The nonzero path counts exactly the low r bits using POPCNT. We checked each of 64 × 64 bit-position and residue combinations for the bitwise mask equation, and every permitted p for the bound. This interpretation trusts the stated instruction semantics, decoder, ELF loader, the mapping of a word to its 64 low-first bits and the hand-written templates. It does not execute every possible word.

* **b0** starts at work+0x60 in the ordinary build, +0x20 under cleanup. j is in rsi or rax respectively. Both branches of the intervening reduction are traversed to check preservation of the endpoint registers, indices and bases. Assume the accumulated count of whole words in ebp or r9d at +0x264 or +0x64. Subtract the low correction before adding the high one, both in 32 bits. Underflow during same-word queries is intentional.
* **p9** starts at the scalar loop at +0x617 or +0x21b with j in rax and completed scratch in r9. The same correction rule combines with 32-bit scratch loads at 4i before high rank minus low rank. The corrected ranks fit by the Lean bounds. Construction, empty-input fill, aligned dispatch, repeated-query shortcut, leading block and control flow into the nominated loop remain outside the instruction claim. Separate theorems cover the abstract aligned and repeat identities assuming their premises.

The [audit](audit.py) added a changed sentinel, all 2,145 ordered endpoint pairs on one word, maximum lengths, all-ones and all-zero data, zero queries and zero words at four layouts. For p9 with n > 0 it checked every scratch slot against the per-bit oracle, including m = 0. All builds passed these additional samples. One-word enumeration uses six data generators. It cannot establish every input or scratch initialisation. The source-to-assembly link remains partial.

### Timing and change of workload

Ordinary fixed source, whole warm calls in nanoseconds. Each cell gives the median b0 time, median p9 time and median paired p9/b0 ratio. [Exact times and ranges](timing.csv) · [Raw observations](timing.json.gz) · [Seeds](seeds.json)

| Queries and class | Pad 0 | Pad 32 |
| --- | ---: | ---: |
| Many, random | 98,778 / 1,558 · 0.0160 | 97,461 / 1,553 · 0.0161 |
| Many, short | 1,512 / 1,508 · 1.0000 | 1,656 / 1,502 · 0.9116 |
| Many, aligned | 98,542 / 992 · 0.0101 | 97,350 / 992 · 0.0101 |
| Many, repeated | 99,189 / 927 · 0.0096 | 98,828 / 902 · 0.0091 |
| Five, random | 415 / 509 · 1.2230 | 411 / 510 · 1.2349 |
| Five, short | 281 / 510 · 1.8087 | 279 / 509 · 1.8253 |
| Five, aligned | 477 / 510 · 1.0624 | 470 / 509 · 1.0783 |
| Five, repeated | 369 / 509 · 1.3779 | 368 / 510 · 1.3838 |

The worst-class 1.05 verdict agrees across pads. Many short requests have an unresolved advantage, with p9 faster on 5/9 and 8/9 seeds and a maximum ratio of 1.118. On each other many-query class p9 won all 9 pairs at each pad. On five queries b0 won every pair except one random seed per pad. The five-query aligned margin was small on some inputs. Three E27 boundary probes replace the first three queries, so those small batches amplify fixed work and the full-range scan. These data cannot locate a general break-even point.

Each distribution used independent fresh seeds, 2048 + seed mod 31 words and either 1024 + seed mod 7 or five queries. Within each process take seven warmed batch medians by class. Pair workers by seed and placement, shuffled within each distribution. The timer includes preprocessing and dispatch at every call. Many uses two repeats, twenty on short, and few uses 64. Exact entries were 0x402140 and 0x402160. Process RSS was 2108–2380 KiB including the caller. CPU 3, sibling 11 with zero observed busy ticks at procfs resolution, 98 involuntary switches across 72 processes. The two distributions ran in succession. Seed and time drift can affect their comparison.

## Stack and compiler intervention

All **20 linked caller checks passed**, even on the four oversized objects. The pilot reproduced eight E28 hashes. The new early-CSE-only builds had distinct object hashes and failed at 4096 just like the two known plain builds. The 256 change removed two previously passing rest builds. These are changes to resource admission only.

| Fixed source and pipeline | Bound in bytes below pre-call RSP | Private stack at 4096 | Private stack at 256 |
| --- | ---: | --- | --- |
| b2 / b3 plain after inlining | ≥4128 / ≥4192 | fault / fault | fault / fault |
| b2 / b3 plus early CSE alone | ≥4128 / ≥4192 | fault / fault | fault / fault |
| b2 / b3 plus scalar replacement alone | 40 / 40 | pass / pass | pass / pass |
| b2 / b3 remaining cleanup alone | 560 / 592 | pass / pass | fault / fault |
| b2 / b3 combined cleanup | 32 / 32 | pass / pass | pass / pass |
| b2 / b3 ordinary O3 | 56 / 56 | pass / pass | pass / pass |
| b0 / p9 ordinary O3 | 56 / 32 | pass / pass | pass / pass |
| b0 / p9 combined cleanup | 40 / 72 | pass / pass | pass / pass |

[stack.py](stack.py) starts with the 8-byte return address and propagates exact depth at each PC and return context for both possible caller residues modulo 32. It follows both arms of direct branches, checks joins, matching return depths and 16-byte call alignment, accounts for pushes, pops, constant adjustments, 32-byte realignment, the observed frame-base restore and actual explicit red-zone accesses up to 128 bytes. The p9 indexed scratch-on-stack write requires an immediately preceding unsigned comparison limiting rbx to 0–3. A call adds another return address. Recursion depth and state count are capped. Unresolved control, an unrecognised update, join disagreement or unsupported instruction produces unknown. The oversized prologues cross 4096 before the first branch. The checker stops there, before the b3 probing loop, giving a lower bound. A conservative upper bound greater than 256 by itself only withholds acceptance. Both rest guard faults confirmed actual violations.

Trust ordinary stack address arithmetic, intact saved state and returns, no asynchronous consumption and no out-of-frame accesses via other registers. The rest builds form three interior pointers with LEA. Manual inspection found spills at rsp+40, +48 and +56 and 32-byte loads through the reloaded pointers. Their data occupy offsets 192–319 in b2 or 224–351 in b3. The checker records the LEAs but does not track these aliases. It is a direct stack check conditional on valid indirect accesses. The depth argument cannot establish ABI value preservation.

The zero-word p9 tail transfer to external memset remained unknown on the ordinary libc link. The common [local byte fill](fill.s) allowed checking the wrapped target, assuming a clear direction flag. Ordinary p9 jumps through a fixed, non-relocated slot in GNU RELRO. Cleanup calls the local target directly. The guard links use the same object and fill with a separate ABI wrapper. Each test starts at the limit and 16 bytes below it on a private mapping with inaccessible pages below. Both placements agreed throughout. Guard samples observe accesses only and may miss an unaccessed excessive reservation. A fault alone cannot identify its cause.

### Faults, costs and maintenance

* A 31 mask replacing 63 failed the local check and exited 15 on the independent oracle. Reversing JE to JNE failed the local check and faulted at the protected boundary. The stack checks still passed. Replacing division by a right shift in b0 preserved its object and passed. The stale b2-cleanup certificate attached to b2-plain was rejected. A red-zone load at −128 with or without a nop measured 136 bytes. The nested-call control measured 32. [Other controls](evaluate.py) gave unknown for indirect control, unrecognised RSP changes, indexed access without the branch bound, bad call alignment and out-of-scope addressing.
* **Lower limit.** Across 20 linked files, checking a trusted cached certificate against the binary and checker digest and comparing to 256 cost 0.89 ms total. Recomputing the static certificates cost 179 ms. Both private placements across 16 objects took 940 ms at 4096 and 834 ms at 256. The selective cost assumes integrity of the stored results. The fresh audit recomputed the checks from source. No functional proof is invalidated by the budget alone.
* **Compiler change.** Keep b0 and p9 model statements and replace compilation, local, stack and sample evidence. b0 needed new register bindings, p9 different offsets. Neither required a new correction rule. Combined cleanup took 10.2 ms to run the endpoint checker across the four changed links and 18.9 ms to compute stack certificates. Compiler plus caller and link cost 770 ms. Prior timings do not transfer. For b2/b3 no Lean refinement of the carry-save counting strategy was supplied. Their compiler results concern only stack, caller and sampled output.
* **Query change.** Retain the same valid range assumptions, binaries, model and endpoint evidence. Retire the prior ranking and repeat the measurements. The five-query processes took 267 ms total. No separate maintainer was assigned. A fresh recheck matched every original build, endpoint and resource decision. The supplementary scratch tests passed. No observed stale acceptance in the tested changes.
* [Per-build costs](costs.csv) separate compiler, caller/link, ordinary oracle, stack, local, limit reassessment and guarded execution from the fresh native audit. [Aggregates](aggregate.csv) include the pilot, an earlier run before formatting the checker, controls and both workload measurements. Recorded operations sum to 27.77 s wall and 26.43 s CPU including 12.56 s wall for the fresh audit. These are single-run operation totals, excluding some orchestration, manual inspection, exploratory object dumps and reporting. One author worked from 14:19 UTC through the first timing at 14:28 and clean native audit at 14:29 on 26 December 2026. Reporting and archive validation completed around 14:34 UTC, about 15 minutes elapsed including machine waits. Model work is separate. Historical development costs and inference cost are unknown.

## Reproduction

Use the Linux x86-64-v3 toolchain in the manifest, including Rust 1.99.1 with llvm-tools-preview (LLVM 23.1.1), GCC 14.2, GNU ld 2.44, Python 3.13, Capstone 5.0.7, pyelftools and GNU time. Use Python with assertions enabled. The scripts read E27 and E28 in place and put builds under `.lake/e29-native`. From this directory, check the archives and rebuild all deliveries without rewriting results.

```sh
set -e
python3 audit.py
python3 costs.py
taskset -c 3 python3 audit.py --fresh
```

For a new collection, use a separate checkout. This writes new observations. It keeps the archived split unless seeds.json is removed in that checkout before timing. Ensure cores 3 and 11 are free and retain the host layout. The [draft](draft.json.gz) supplies historical effort only. The fresh audit checks the final certificate identities. The manifest includes timestamps, so collecting again changes its hash. Refresh the sibling bitmap proof binding before auditing the new collection.

```sh
set -e
for script in build29 prepare evaluate endpoint timing
do
    taskset -c 3 python3 "$script.py"
done
(cd ../proofs && taskset -c 3 python3 -c 'from audit import bitmap, Path; bitmap(Path("data/audit"))')
taskset -c 3 python3 audit.py --fresh --record
python3 costs.py --write
python3 audit.py
```
