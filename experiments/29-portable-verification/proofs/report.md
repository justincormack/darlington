# 29.3 and 29.6 · What did reusing a proof save?

**Direct authors finished the full sequence first in all three matched blocks.** They also invented their own reusable lemmas. The portable route took 35.4 s more in aggregate through acceptance than direct proof, and 19.0 s less than the executable families. Against families it won two blocks and lost one. Every route covered every model obligation. The useful asset here is the argument about extending a committed prefix. Requiring a separate library structure did not improve delivery in this sample.

## Fixed models and observed expenditure

[Registration](registration.md) and [manifest](data/manifest.json) preceded scoring at commit 2b1138a. The scalar and packed pilot finished in 57.93 s after a failed attempt. We strengthened the packed model after the pilot to check both members of a lane pair. The scored sessions started with three [fixed models](models/Spec.lean) and budget 120 s. Another 110 s per fresh maintainer covered five [new targets](models/Changes.lean) starting from the last accepted cold source. Separate inherited controls had 120 s. All 21 CLI sessions had distinct thread IDs, exited normally, and submitted all targets within budget. Only Work.lean changed among the pre-existing packet files.

Seconds from CLI launch to first passing batch, then to full acceptance. The cumulative column adds the cold and maintenance completion times. The last column charges both entire CLI lifetimes including any post-acceptance edits, and both packet preparations. It excludes the common study setup and the separate evaluator audit below.

| Block | Route | Cold first | Cold complete | Maintenance complete | Cumulative | Whole sessions + packets |
|---|---|---:|---:|---:|---:|---:|
| 1 | I | 24.89 | 34.44 | 35.47 | 69.91 | 83.08 |
| 1 | P | 31.35 | 39.55 | 45.90 | 85.45 | 95.21 |
| 1 | E | 26.78 | 35.81 | 53.97 | 89.78 | 101.79 |
| 2 | I | 21.98 | 44.10 | 41.39 | 85.49 | 95.32 |
| 2 | P | 32.64 | 58.05 | 47.16 | 105.21 | 113.62 |
| 2 | E | 27.12 | 44.58 | 47.96 | 92.54 | 101.30 |
| 3 | I | 25.40 | 33.98 | 41.70 | 75.68 | 85.38 |
| 3 | P | 31.61 | 42.60 | 52.20 | 94.80 | 107.42 |
| 3 | E | 33.18 | 44.25 | 39.87 | 84.12 | 97.37 |

[Individual submissions](data/audit/observations.csv) give first acceptance per target. [Paired charges](data/audit/matched.csv) include incremental checker time, clean audit and output tokens. In cold block 2 the packed step preceded the unconditional step. In maintenance blocks 1–3, predicate, encoding and strict writes respectively came first. Authors could batch targets and some batched everything. Completion times for batched changes cannot be split into isolated marginal costs. Here are the sums across three replications, in seconds. Within each session the cost of creating the family or reusable argument is already included.

| Route | Cold complete | Maintenance complete | Both complete | Whole sessions + packets | Incremental checker CPU | Clean audit CPU | Dependency inspection CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| I | 112.52 | 118.56 | 231.07 | 263.79 | 4.83 | 6.05 | 7.00 |
| P | 140.19 | 145.26 | 285.46 | 316.25 | 4.48 | 5.70 | 7.02 |
| E | 124.63 | 141.81 | 266.44 | 300.46 | 4.55 | 5.71 | 7.15 |

The three **inherited** controls finished at I 30.59 s, P 46.75 s and E 46.67 s. Each used direct_spec, stable, extent, combine and four from [Models27](../../27-representation-optimisation/Models27.lean), counting transitive dependencies. All also received reuse, needed only for the bitmap model here. No generators or route libraries came with those lemmas. Construction cost in experiment 27 is unknown. One control per route cannot establish a general inheritance effect.

The common study setup ran approximately 243 wall seconds from first inspection at 14:19:14 UTC to launch at 14:23:17 on 26 December, including the overlapping pilot. Charge it once to the study. The seven waves took about 379 wall seconds on CPUs 0–2, with overlapping evaluator development and intermittent checks on those CPUs. Across all 21 scored CLI sessions including inherited controls we observed 1,012.36 session seconds and 7.58 packet seconds. Reported inference was 1,906,145 input tokens including 1,744,064 cached, and 23,156 output tokens. Monetary cost and inference CPU are unknown. Evaluator software and report writing overlap other work and have no isolated active-time reading. These are bounded observations on one host and one CLI version. No native build or performance measurements are charged to one arm alone.

## What carried forward

The common Step proposition already specifies a boundary between old prefix and next block. An author had to prove it for each fixed implementation. This common decomposition, ordinary factoring in I, and short, easily enumerated blocks limit separation between routes. P1 and P2 executed a filter family with exact or full width and rewrote the actual implementations to those outputs and widths. P3 used a record of input, emission and width functions. Its specialisations reduce to the three models. E used a block contract between local filter equality and the Step theorem in each replication. All three I authors factored their direct proofs through a shared step lemma. I1 fixed oddness in that lemma and adapted it for even selection. I2 and I3 quantified over the predicate.

[Dependency records](data/audit/dependencies.csv) follow Lean constant references through generated declarations in each final proof. All 45 maintenance targets have a dependency on a cold theorem. No change target depends on another branch's target. All nine maintainers wrote impact notes before submission and identified the three invalidated assumptions. We saw no stale acceptance when rechecking. Each maintainer saw all changes together, so knowledge and generic helpers could cross branches. They did not see another author's work.

| Old claim | Change and disposition | Evidence actually reused |
|---|---|---|
| Conditional odd singleton, exact write width | Unconditional write, one slot even on rejection. Replace local emission and instantiate the step proof | All routes retained the prefix proof. The generic capacity premise still covers one slot |
| Singleton production | Pack a group of four. Replace lane production and prove a wider store fits | Same step or family theorem with new local evidence in every block |
| Odd byte-row selection and odd cleanup | Even parity. Retire the odd specialisations and instantiate generic predicates or adapt a specialised argument | E1–3 retained both generic local proofs. P1–3 retained their generic packed proof. I1 introduced evenStepAux. I3 re-established packing |
| Byte decode at the odd mask | Dword decode using three low bits. Replace or relate the decoder and retain the prefix argument | E2 and P2 proved row equality and retained the byte proof. E3 retained permute_filter. Others checked the new mapping directly |
| Capacity covers four writes | Strict final suffix. Retire fixed-width writes, use a prefix mask and prove the write end is committed | All retained a packed result or filter fact for the original predicate. I1–3 also reused c0 directly for protected scalar cleanup |

No unnecessary old *target* was resubmitted in maintenance. The clean audit re-elaborated the parent, while the selective checker imported a freshly built parent module and checked only submitted target sets. The whole module preparation charge remains in packet time. For maintenance alone the 23 selective batches cost 6.14 CPU seconds and the independent clean rebuilds cost 10.03 CPU seconds plus 10.57 for graph inspection. Selective checking here means precompiled prior proofs and cumulative batches, without a fine-grained incremental Lean server. Across all phases six of 57 batches failed initially. The cold failures were one invalid decision tactic in I2, argument mismatches in P1 and P2 and unsolved goals in E2 and E3. Inherited P1 had a simplification mismatch. None of the maintenance batches failed. All 51 successful batches passed a fresh independent check, covering 81 distinct session-target pairs. The six failures are charged in the observed submission times.

## Scope of the checks

[Bound identities](data/audit/bindings.csv) identify the same frozen workers for every route. The model arguments apply to a local step over arbitrary natural-number words with modular sum, room for the next group and a committed prefix. The scalar assembly worker shares the conditional model. Packed targets include the scalar cleanup where applicable. No CLI author changed a native executable. Connecting local equations to the actual loads, stores, control flow and compiler outputs is a separate [native obligation](../compact/protocol.md). Hashes identify which obligation to attach.

The evaluator's [additional Lean checks](models/Bridge.lean) prove the pair and permutation equations for all masks, agreement with Models27.four, count from predicate bits and the horizontal sum relation for four wrapping accumulators. walk_ok composes an arbitrary sequence of steps given a valid decomposition. strict_suffix extends the per-step write bound to arbitrary future input. retired gives rejecting examples for the old widths. This is an abstract trace of consecutive writes. Detecting temporary writes in machine code still needs the concrete boundary checks. These supplementary proofs were outside the route scores.

The [bitmap model](models/Bitmap.lean) starts from low-first 64-bit words and counts true bits in the flattened half-open interval. construction proves every entry of an n+1 slot running sum by scanl, independent of prior scratch. endpoint and residual handle the aligned one-past endpoint without reading a word. rank_spec and indexed_spec relate scratch and endpoint corrections to the flattened count. scan_index transfers Models27.reuse, accounting for wrapping subtraction before adding the right correction, including transient underflow. batch proves equality in query order for arbitrary valid lists, including empty, repeated, overlapping and same-word intervals. The zero-word shortcut writes zero counts. Aligned and repeated shortcuts are separately conditional on correct dispatch. This model leaves actual scratch stores, popcount instructions, dispatch tests and query-loop correspondence to the [native work](../native/register.md). There was one evaluator author and no matched route timing for bitmap.

The bitmap development window was about 148 s from inspecting available lemmas through the first full passing check. It included monitoring the CLI runs. The supplemental compaction work occupied about 74 s through the first passing check. [Bitmap](data/bitmap-timings.txt) and [compaction](data/bridge-timings.txt) compiler logs include failed iterations. The clean evaluator reruns took 0.46 CPU seconds for bitmap and 0.38 for compaction excluding imported module compilation. This is additional evidence outside the 21-session cost comparison.

## Replay

Use Lean 4.37.1 and the frozen CLI version in the manifest. From this directory, use a scratch location to avoid replacing recorded times.

```sh
out=../../../.lake/e29-proofs/replay
python3 audit.py "$out"
python3 bridge.py "$out"
python3 bindings.py "$out"
python3 summary.py "$out"
cmp "$out"/dependencies.csv data/audit/dependencies.csv
cmp "$out"/bindings.csv data/audit/bindings.csv
python3 bindings.py data/audit change-E1 > "$out"/Example.lean
lean -j1 "$out"/Example.lean
```

The audit reconstructs definitions and every passed source without importing submitted oleans, adds fresh declarations at the frozen expected types, checks axiom lists and inspects the final proof graph. Lean, Std and the small evaluator scripts are trusted. The protocol relies on honest use of the supplied folder. [Fault results](data/audit/faults.json.gz) accept the original and comment edit and reject a wrong theorem, placeholder, assumed axiom, missing capacity premise, swapped mask, malformed pair and incorrect scalar tail model. Bindings also reject a mismatched target and a wrong placement. These controls test the model layer. A real source edit can leave that model unchanged.

The compressed files under data contain prompts, hashed thread identifiers, command outputs, impact notes, timings, token counts, individual submitted Lean sources and all failures. To run fresh authoring sessions use a separate checkout with empty session output paths, the same CLI credentials and CPUs, and run `python3 study.py launch`. Existing archives are skipped. These sessions incur new inference and will vary. A second clean replay reproduced the recorded dependency and binding tables byte for byte. The [pilot](pilot.py) is independent of the registered launch.
