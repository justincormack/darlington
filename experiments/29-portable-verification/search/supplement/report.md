# 29.5 supplement | Offering fresh portable arguments

This sensitivity check came after the [matched study](../report.md). Three new sessions ran concurrently on CPUs 5–7. Each received the same C prompt, cold-start Rust, common tools, witness decoder, public data and deadlines as the corresponding C run. We replaced only the mathematical helpers above the unchanged theorem in Goal.lean. From [cold E1](../../proofs/data/cold-E1.json.gz) we took Block, direct_filter_eq and block_step verbatim, with Step from the [common specification](../../proofs/models/Spec.lean). The evaluator's preflight proved delivery using block_step. Neither that tactic body nor any previous solution or measured candidate entered the packets. The [registration](protocol.md) preceded launch.

The main comparison stays frozen. These three sessions share the E1 treatment and ran at a different time from the B and C controls. Retiming earlier long choices on the same five fresh seeds helps interpret the magnitudes but gives no new matched control. Scores use the registered maximum over four class medians and both placements. The same limits on native assurance apply.

### Outcomes

**All three agents used direct_filter_eq. None used block_step.** Two distinct tactic programs covered all 84 passing trials. Independent Lean replays with only direct_filter_eq succeeded, with propext as the only reported axiom. Removing that last helper left an unknown identifier in both scripts. The portable package supplied something useful, but the delivered proofs needed only its elementary filter lemma. The common search target permits that shortcut. These runs provide no evidence that the more general contract improves optimisation search.

Ratios below compare to the ordinary full-O3 starter. Cold scores include one complete preparation per independent start. All three kept the fallback at the cold 50-second checkpoint. Under the marginal budget all three improved by 50 seconds. Session 2 switched to assembly for the long choice. The other deliveries used ordinary optimised Rust. All changed nominees used AVX2 table permutations, with a scalar tail.

| Session | First acceptance, s | First faster edit, s | Marginal at 50 s | Marginal at 105 s | Cold at 105 s |
|---|---:|---:|---:|---:|---:|
| [1](fresh-1.json.gz) | 15.61 | 34.21 | .420 | .422 | 1 fallback |
| [2](fresh-2.json.gz) | 15.33 | 32.38 | .426 | .433 | .466 |
| [3](fresh-3.json.gz) | 13.45 | 32.32 | .430 | .390 | .444 |

On these same new seeds, earlier B long choices scored .446, .411 and .401. Earlier C long choices scored .389, .385 and .407. These ranges overlap the new results. Session 2's assembly was slower than its 50-second Rust at pad 0 and faster at pad 32. The longer budget improved the worst reserve result only in session 3.

Summed time to first acceptance was 44.39 s here, versus 79.10 in B and 43.12 in C. Summed time to first faster edits was 98.90 s versus 126.92 and 104.77 respectively. Charging the single E1 batch and wrapper once raises the new totals to 116.19 and 170.71 s. The observed marginal advantage over B did not recover that full charge. These outcomes cannot isolate the cost or benefit of separately packaging the induction lemma.

### Accounting

The E1 author took 35.807 s to full cold acceptance including the earlier conditional and overwrite steps. We charge this entire batch because we have no isolated cost for just its first two declarations. Whole CLI lifetime was 40.897 s plus 0.230 s packet setup if charged to exit instead. Those are already in 29.3 and should be charged only once across a combined sequence. Extracting and testing the packet took another 36 s including two failed preflight attempts using Lean rewrite and order lemmas. Common launch preparation took 14 s more before the 14:38:43 UTC launch. No per-agent hint or extra deadline was given.

A new sequence spending 71.807 s before optimisation has the shared starter at 50 s and 33.193 search seconds left by 105 s. For a sequence reusing one library across three starts, charge the preparation once and add the three actual session times. The marginal scores show what was delivered at 50 and 105 search seconds after preparation. Per-trial build, oracle, Lean and timing costs are included in those deadlines.

Three sessions used 305.98 active seconds plus 0.73 s packet preparation and 56.28 child CPU seconds, including 22.17 CPU seconds of timed Lean checks. Reported CLI usage was 924,674 input tokens including 874,729 cached and 6,277 output. Reserve checks and timing took 18.19 s elapsed and 16.59 child CPU seconds over 15 recipes, 150 pairs. Four busy ticks were observed on the sibling. Replays included independent proof ablation and the original linked local witnesses, oracle, ABI and guarded-stack tests. The primary study's stronger static coverage probe was outside this supplement.

### Reproduction

From this directory `python3 evaluate.py` checks archived packets, nominations and reserve scores. The three linked session logs contain sources and transcripts. See [public choices](choices.csv), [per-session costs](costs.csv), [class observations](classes.csv), [reserve ratios](scores.csv) and [raw measurements](reserve.json.gz). For a fresh reserve replay in a disposable copy use `python3 evaluate.py run`. The launch code reuses the [primary environment](../reproduce.md). For a new paid trial remove only the old fresh-1, fresh-2 and fresh-3 gzip files in a disposable copy. Run `python3 fresh.py check`, `python3 fresh.py run`, inspect with `python3 evaluate.py inspect`, then `python3 evaluate.py freeze` and `python3 evaluate.py run`. The archive includes the same public pilot reference times as the primary. The new reserve measurements and CLI logs use separate scratch paths.
