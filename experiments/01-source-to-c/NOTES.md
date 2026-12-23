# Experiment 01 notebook

## Smoke test

The first list sum inferred a borrowed parameter and the harness reused a fold helper from the candidate for its input check. That couples the harness to the selected candidate. Switching to an exported entry point and a distinct XOR check gave an owning parameter in the IR, a decrement inside the kernel and a single external call between timer reads. Check each subsequent candidate against the same harness.

## Fusion

**Before inspection.** Filter even UInt64 values, square and sum modulo 2⁶⁴. I expect list filter and map to survive as distinct traversals, with Lean specialising the higher-order operations. The reference may reuse unique cons cells but should need fresh cells when shared. The derived fold should have fewer calls and allocations and cheaper C compilation. I predict its largest runtime advantage on shared lists. No natural single attribute requests this fusion.

**After inspection, before pilot.** The reference IR has filterTR, mapTR and foldl specialisations. Both TR loops call reverse, check exclusivity and have reuse-failure allocation paths. Map also boxes each square. The fused hot loop unboxes values and never constructs a list. I expect both unique and shared to benefit even at O1. Unique inputs still need disposal, which could mask part of the gain.

**Pilot and sampling decision.** Shared lists at 256, 4096 and 32768 elements ran safely. At about 262k elements per batch the fastest fold took roughly 0.3 ms. Double that batch. Use five screening rounds followed by nine fresh rounds for the full matrix, including every possible contender. Fix this count before inspecting comparisons. Include a new process per sample and retain warm OS caches.

In the fusion perf log Python buffered the four labels until the end. They describe blocks in order (D3 unique, D3 shared, R3 unique, R3 shared). Flush each label before subsequent runs.

## Higher-order reduction

**Before inspection.** All three variants traverse once and use the same order-sensitive rolling hash with UInt64 wraparound. The smoke and fusion folds suggest Lean may specialise the known function even without an attribute. Expect D and A to avoid per-element closure calls and boxing. R may retain them if the recursive helper blocks specialisation. If Lean specialises R, expect similar runtimes but extra compilation and object text for the generic body in R and A.

**After inspection.** R calls reduce and its body boxes the accumulator and calls lean_apply_2. A retains this generic definition but kernel calls a separate specialised loop, with the same multiply and XOR operations as D. Expect A and D to tie on runtime with a large advantage over R, especially shared. D should compile more cheaply than A. Use the fusion workloads and the same five plus nine rounds.

## Sparse array update

**Before inspection.** Increment every sixteenth element with wraparound. Read the old values from the original snapshot (R) or the evolving result (D). Each index occurs at most once, so earlier writes cannot change the next read. Expect R to retain the original across the loop and copy once even with unique input. D should copy only when shared. Predict similar C cost, and a runtime advantage for D only with unique inputs. Both should keep bounds checks. No attribute should be needed.

**After inspection.** R passes the same array twice to the specialised loop (borrowed snapshot and owned result). D passes one owned array. Both call lean_array_get_borrowed and lean_array_set. The pinned header calls lean_copy_expand_array_nonlinear if the destination is shared. Count nonexclusive destinations immediately before set in an untimed probe. Expect one per call except D unique, which should have zero. Keep three sizes, both regimes and the same five plus nine rounds.

An additional test against an indexed list specification ran on the pinned CPU during the start of Update build screening round 0. Its impact is visible in wall versus CPU time. Retain those observations. The nine follow-up rounds used for conclusions were separate.

## Expression evaluation

**Before inspection.** Fix a small arithmetic AST and feed it changing UInt64 values. Preserve the same fold, ownership and inputs for both kernels. A tiny printer should remove all recursive evaluator calls from D. Expect Lean to lift R's AST out of the loop but retain dispatch. Predict cheaper C compilation and faster execution for D, particularly shared. A generic operation attribute is unlikely to evaluate a recursively changing AST at compile time. Also generate and prove a second expression as a correctness check only.

**After inspection.** The reference IR has closed program constants, and generated C calls eval from each fold step and recursively within add and mul. The apply sites in constructor eliminators are off this path. D is arithmetic inside the fold. Predict a large advantage even with shared static program nodes, and less candidate C work because this module no longer builds the interpreter at all. Keep the same workloads and five plus nine rounds.

## Follow-up — cached interpreter

**Before measuring.** Whole-module expression compilation saved about 32 ms at 4096 shared inputs. I expect that advantage to shrink if we can reuse a separately compiled interpreter. Compare three ordinary Lake release builds after changing just a literal. Use five screening rounds then nine follow-up rounds, paired and shuffled. Compare both interpreter layouts against the same edited residual code. Treat generation and proof as separate work and check results after each edit.
