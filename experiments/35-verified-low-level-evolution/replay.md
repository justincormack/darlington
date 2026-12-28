# Reproduction and effort

Use the pinned x86-64 Linux environment in [tools](tools.md), [machine setup](machine/report.md), [Rust notes](rust/report.md) and the [host and compiler manifest](library/bench/baseline.json). The commands below start from this experiment directory with the repository's Lean pin. CPU numbers, sibling topology and perf access are host-specific. Run in a disposable copy for timing regeneration. Do not disable Python assertions.

## Recheck

Build the pinned decoder once using `machine/setup.sh` if the cache is absent. With that installed the following commands worked from a clean export of the experiment, lean-toolchain and the local Python environment.

```bash
./pilot/verify.sh
./rust/verify.sh
(
  cd retention
  python3 prepare.py
  bash init.sh
  bash make.sh
  for arm in B1 B2 B3; do
    (cd "$arm"
     export LEAN_PATH=.
     for f in R0 R1 R2 Open; do lean -o "$f.olean" "$f.lean"; done)
  done
)
(cd library && bash replay.sh && python3 compare.py)
```

The first command replaces pilot timing and decoder observations. The source check compares regenerated MIR and Lean terms and checks both versions. The retained submissions replay with nonfatal deprecation and unused simplifier warnings. The timestamped submissions and forecasts are historical. [Retention](retention/report.md) gives the additional scoring commands. See [source mutations](rust/mutations.md) for the separate control run.

[Library replay](library/replay.sh) rebuilds all 66 benchmark entries and checks identities against three manifests. Some entries deliberately have identical executables. It rechecks Lean, linked faults, fresh alias probes, all measured routine slices and the alternative factorisation. The 28 baseline, 196 search and 274 evolution checks pass with exactly two expected refusals in ordinary Horner mode. Both placements of search ID 8 pass in expanded mode. One complete replay took 58.27 s wall, 54.07 user and 4.79 system. Logs under library/build are disposable. SHA mismatch on a different machine requires re-establishing correspondence before reusing claims.

The initial worker checker was frozen at 87f8b8c. Commit 61ec0e0 added caller checking. Commit f1b9d32 still used whole-width addition. To compare with that encoding pass `--whole` to check.py. For the alternate algorithm use `--expanded`. Reading [audit records](library/evidence/evolution.jsonl) in order gives build index, placement, symbol, address, bytes, SHA-256 of those bytes, leaf-to-solver-ms mapping, verdict and elapsed seconds per routine. Each alias entry includes both disjoint and exact-alias leaves. Read the original [search refusals](library/evidence/search.jsonl) alongside [the subsequent replay](library/evidence/search-carry.jsonl). These records supplement the per-session training files.

To generate new performance records run `bash campaign.sh baseline`, `bash campaign.sh search` and `bash campaign.sh evolution` in library/bench after moving the matching CSV, JSON and report files aside in the disposable copy. The extra reference tables for the baseline are optional. [Measurement details](library/bench/README.md) define the data, warmups, shuffle, placements, ratios, counters and diagnostics. The original CSV files use LF endings. The reporting commands need no further timings. From library, `python3 costs.py` rebuilds the selected checkpoints, and `python3 plot.py` regenerates the figure with Matplotlib.

## Cost ledger

All dates are 28 December 2026 UTC. Time is an elapsed proxy for effort. Several sessions run concurrently. Agent intervals include script waits. Never add subprocess time to an interval already containing it. Token counts, price and exact active reasoning time were unavailable. There was no human implementation session.

| Work | Approximate agent-minutes | Basis |
|---|---:|---|
| Parent coordination, B pilot code, common harness and verifier, evaluation, writing | 32 | 11:53 through about 12:25, including waits. About 7 min through pilot construction, 4 for matched study, 12 through library and trials, remainder evaluation and reporting. |
| Pinned machine tools | 5.7 | [Setup](machine/report.md), including an abandoned checkout |
| Pilot functional model | 3 | [Model](pilot/model.md), joint construction of layers |
| Rust pilot, A1 route | 7.3 | [Intervals](rust/report.md), including 31 s shared implementation for A1 and A2 |
| Pilot independent review | 3.25 | [Review](pilot/review.md) including relink |
| Three retained-evidence sessions | 4.60 | 276.05 s fixed plus open work, excluding common services |
| Library model and native harness | about 7.5 | [Model](library/model.md) and [measurement](library/bench/README.md). Includes preparing later lemmas. |
| Two primary histories | 9.83 | 590 s, including their baseline authors. Local tests and retries included. |
| Additional search and caller sessions | 5.34 | 320.49 s, outside the primary trajectories |
| Independent library and evolution reviews | 4.45 | 136.2 and 131.0 s |

The ledger accounts for roughly 83 agent-minutes, with minute-scale uncertainty from handoffs, documentation and rounded intervals. This is well inside the 12-hour cap. Registration through pilot review and shared preparation for each later stage stayed below their separate ceilings. A standalone pilot workflow would include the common model, harness and its implementation. A1's logged total already includes the shared Rust implementation. A2 would charge that 31 s plus the machine tools and joint solver work. B would charge about a minute of assembly plus those same tools and solver. Joint A2/B work was about four parent minutes interleaved with harness checks. These rough shared costs prevent a precise ranking of complete standalone workflows. The per-packet time axis excludes preparation and independent evaluation for both languages.

* [Cold and warm replay](rust/report.md) records initial and repeated source checks. [Machine setup](machine/report.md) separates acquiring and building Kraken from using the decoder. The retention sessions inherited compiled imports.
* [Selected release rebuilds](library/evidence/costs.jsonl) give wall and CPU seconds in that order. Clean adapter plus padding took about 85 ms. Compiling the changed worker took 33–36 ms in Rust and 7–9 ms for assembly. Links took 13–15 ms. The edit rebuild retains common objects and rebuilds the whole single worker. No compiler incremental cache or OS cache flush was used.
* Baseline, search and evolution reserve sessions took 4.40, 22.39 and 27.00 s elapsed, respectively 4.22, 21.48 and 25.80 CPU s. Keep all samples, including occasional sibling activity. Counters are diagnostic estimates. Worker training used shorter runs and separate CPUs.
* The explicit carry experiment began around 12:15:20. The local change and first diagnostic took about 20 s including inspection. The expanded proof and solver mode were added around 12:17:30–12:18:00. These are shared parent interventions outside scored search. They do not retroactively reduce the cost of the original trials.
