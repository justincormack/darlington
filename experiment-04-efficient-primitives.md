# Experiment 04 — Efficient primitives, storage and alignment

[Results and reproduction](experiments/04-efficient-primitives/report.md)

## Aim

Which ordinary Lean expressions and representations reliably produce efficient native operations? When does a stronger guarantee justify the cost of constructing, proving and maintaining it?

Run three small studies before choosing a larger application. The instruction study stands alone. Test storage before alignment so the alignment study can use an actual buffer, element width and consumer. Keep the [static selection controls](experiment-03-static-selection.md) where they apply.

## 1. Instruction idioms

Start with rotation and count-leading-zeros (CLZ). They exercise two different routes through the pinned toolchain. Lean 4.37.1 provides `BitVec.rotateLeft` and a compiler simplification theorem `BitVec.clz_eq_clzFast`. Check what reaches the native loop. Extend the same comparison to the remaining rows.

| Operation | Semantics and cases to pin down |
| --- | --- |
| Rotation | UInt64, constant and dynamic counts modulo 64. Include counts 0, 63, 64 and 65. |
| CLZ | Return 64 on zero. Exercise powers of two and adjacent values. |
| Population count | Count all 64 bits. Include zero, all ones and sparse and dense masks. |
| Saturating addition | Clamp unsigned addition at the maximum. Include sums just below, at and beyond the limit. |
| Wide multiplication | Return both halves of the unsigned 64 × 64 product. Check carries and consume both halves. |

For each row compare a readable Lean specification, an explicit fixed-width idiom, an existing Lean operation where available and a small C intrinsic or compiler builtin where supported. Keep widths, overflow, result representation and edge behaviour equal. Guard zero and shift boundaries before invoking C operations with restricted domains. Record unsupported cases. Use direct C as a lowering control and account separately for any Lean-to-C call overhead. Batch identical dynamic inputs and consume the results. Keep conversions or tuple allocation visible in the cost breakdown.

Use the pinned generic target at O1 and O3, then one explicit target-feature change where supported by the host and relevant to the operation. Inspect the emitted C and native loop for calls, boxing, instruction sequences and dependence on optimiser recognition. Separate target availability from source expressibility. Cross-compiled code on unsupported hardware provides inspection evidence only.

Try standard Lean identities or bit-vector reasoning for equivalence. Record proof effort and checking cost, including unsuccessful attempts. Differentially test full-width edge cases and seeded inputs. A proof about Lean values leaves the C implementation and ABI to check separately. Report execution, compilation and proof costs for each idiom alongside the observed lowering and conditions for preferring a primitive. Leave the recommendation open where evidence is weak.

## 2. Contiguous unboxed storage

[Experiment 02](experiments/02-property-driven-updates/report.md) found that avoiding a backing-array copy could move thousands of last-reference releases inside a dense update. Does that reversal survive when elements occupy contiguous bytes?

Inventory the pinned library and runtime. Confirm the physical representation using emitted code and the runtime interface. Keep `Array UInt64` as the boxed baseline. Try a `ByteArray` containing eight bytes per logical UInt64, with a documented byte order, and any existing directly addressable unboxed UInt64 storage that the toolchain actually provides. Start with ordinary Lean accessors. If byte assembly dominates, use a small native access control to separate representation cost from accessor cost.

- Relate reads, writes and logical length to the boxed specification. Check offset arithmetic, wraparound, first and last words, empty inputs and unchanged neighbours. Prove a round trip or update lemma where tractable. Distinguish a logical model from verified correspondence to native storage.
- Repeat the same sparse and dense schedules, with both snapshot and current-value semantics, early release and a genuinely required original. Keep schedule representation fixed. Check that changing storage preserves the selected implementation's preconditions.
- Compare a producer that creates the target layout directly with one that converts an existing array. Measure construction, updates, consumption, disposal and the complete pipeline. Record backing copies, bytes moved, per-element boxing or reference-count operations, bounds checks and memory use where measurable. Separate removal of element destruction from changes in locality and access instructions.

Carry one measured layout and a contiguous traversal such as its summary reduction into the alignment study. Preserve a negative result if the unboxed representation costs more overall.

## 3. Alignment by construction and through slices

Choose a specific access width and alignment requirement justified by the consumer. Record the guarantee for the **payload address**, including header and padding, and what keeps it valid across allocation, copying, resizing and slicing. If ordinary Lean cannot express or guarantee the desired alignment, document the boundary and use a small separately labelled native allocation control.

Prove the offset rule for a slice with base address `p`, byte offset `d` and required alignment `a > 0`. Given an aligned base, the slice is aligned exactly when `d % a = 0`. Apply it to element offsets and nested slices. Establish bounds and absence of offset overflow separately. A theorem about offsets still needs evidence for the base address and its lifetime.

| Path | Comparison |
| --- | --- |
| Unknown alignment | Use a legal general access path on both aligned and offset inputs. |
| Established by construction | Choose a layout or padded stride that preserves alignment. Pass the guarantee to the implementation and inspect what the backend learns. |
| Runtime checked | Check the actual payload or slice address once per buffer and fall back on failure. Charge for checking and any copying. |

First compare paths on the same aligned data to isolate knowledge from physical layout. Then vary valid offsets, including one that loses the guarantee, and compare the general and checked paths. Never pass a misaligned address to a path requiring alignment. Keep length, work and aliasing conditions comparable. Measure padding, construction, tail handling and reuse as well as loop time. Record any alignment information visible in generated code, including cases where all paths lower alike.

## Common evidence and stopping point

Use standard Lean, Lake and the existing C toolchain. Reuse the [first experiment's controls](experiments/01-source-to-c/method.md) for matched flags, paired runs and separate compilation costs. Record correctness requirements, guarantees established by construction, information visible to the compiler and measured benefit separately. Keep discovery and proof authoring costs separate from recurring verification, compilation and execution.

For stable findings, add a small check on the relevant function or reachable loop, such as absence of per-element indirect calls, a guarded fallback or an allocation that should have disappeared. Scope each check to the tested target and flags, allow equivalent instruction sequences and retain inspection commands. Avoid matching complete assembly listings or inferring speed from instruction counts.

Commit each study independently with readable source, proof status, assumptions, raw samples, representative IR/C/assembly observations, negative findings and reproduction commands. Finish with a short list of reusable idioms, layout obligations and remaining gaps. Choose a larger workload that exercises two or more findings. Defer new infrastructure and compiler changes until repeated evidence identifies a specific need.
