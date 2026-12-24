# Experiment 14 — Replay real software evolution

**Completed.** See the [report](experiments/14-software-evolution/report.md),
[cumulative comparison](experiments/14-software-evolution/cumulative.svg)
and [reproduction instructions](experiments/14-software-evolution/reproduce.md).
The design below predates the replay. The report explains how the two
maintainers automated routine decisions, how gates were shared for
identical trees and how elapsed effort was approximated.

## Aim

**Does retaining an executable reference, derived alternatives and their
assumptions pay for itself over a real sequence of upstream changes?**
Compare with a competent maintainer who merges the same improvements
directly. Both may accumulate valuable work. The most informative
comparison is the extra cost and benefit of retaining the alternatives.

[Experiment 09](experiments/09-rust-evolution/report.md) changed a
receiver we designed. [Experiment 12](experiments/12-profile-guided-improvement/application-report.md#126--when-an-upstream-change-overlaps-our-patch)
backported one known upstream change to ripgrep. Here upstream chooses
the order, content and frequency of changes. Include quiet revisions,
new behaviour, dependency changes and reversals. An optimisation that
still applies cleanly might now be wrong, redundant or slower.

Use [ripgrep](https://github.com/BurntSushi/ripgrep) first. Reuse the
measurement techniques from 12. Its patches, evaluation inputs and
known overlap are prior knowledge. Do not use them as new discoveries.

**Prediction.** Direct edits should cost less for unconditional local
changes. C has the best chance of recovering its overhead when a caller
changes an assumption without causing a merge conflict, or when part
of an improvement becomes redundant. Record these predictions per
candidate before seeing the next revision.

## The three branches

| Branch | What a maintainer gets at each step | What ships |
|---|---|---|
| A — upstream | The unmodified tree at this revision | Ordinary optimised upstream build |
| B — direct edits | Upstream changes and B's own code, tests, comments, benchmarks, issues and Git history | Successful edits integrated in the ordinary source |
| C — retained alternatives | Upstream changes and C's own history, current executable reference, derived edits, applicability conditions and supporting evidence | The selected implementation with the same compiler settings |

B can write excellent tests, document assumptions, consult old code,
compare with A and revert edits. Do not cripple it to create a contrast.
C must keep a runnable route to current reference behaviour for each
alternative. An upstream function plus a small patch and a test that
builds both versions may suffice. Avoid an extra runtime branch where
the choice is static. Charge for keeping the reference usable, checking
properties and testing alternatives, even when none ships. Record any
convergence between the two approaches.

Use one common discovery session at the start. Give both branches the
same candidate code, rationale, development measurements and initial
tests. This controls for who found the better idea. Each branch pays
the full discovery cost in its standalone comparison with A. It cancels
in C versus B. Report the actual shared expenditure once. This design
primarily measures maintenance and reuse. It cannot tell us whether
one method discovers better initial ideas.

## 14.1 — Freeze a history and a fair comparison

### Replay boundary

Use the [15.1.0 checkout from 12](experiments/12-profile-guided-improvement/setup.sh)
only as a fixed landmark. Start 100 first-parent steps before it and
replay the next **50 consecutive first-parent transitions** towards it.
The last tree is still 50 steps before the landmark. A merge contributes
the complete change from its first parent once. Follow ancestry even
when author dates disagree. Never select commits by which files they
touch. Count the starting tree separately as revision zero.

A small feeder outside the maintenance workspaces prepares the sequence
and commits a digest of the ordered manifest before discovery. Check
availability and that revision zero can build and run the required CLI
cases. If infeasible, document the failure and freeze a replacement
window before optimisation. Do not move the window to find conflicts
or more favourable results. If little relevant code changes, report how
little exposure the study achieved.

- Release only revision zero, then one upstream tree, its change from
  the previous tree and its contemporary message at a time. Local
  histories must end there. Keep the full clone, future refs, later
  issues, release notes, the Experiment 12 checkout and other branch's
  decisions outside each maintainer's view. Stage locked dependencies
  separately. Disable network access for maintenance.
- Give B and C independent fresh contexts with the same model, tools
  and instructions except for the maintenance method. Alternate which
  goes first. Carry forward only that branch's history and records.
  Keep the evaluator's private ledger separate. Freeze both decisions
  and their deadlines before releasing the next change. Record input
  hashes and reveal order. Publish the manifest and decisions at the end.
- Familiarity with modern ripgrep cannot be erased. Log recognised
  changes and ideas remembered from later code. Separate those from
  independently motivated decisions. If isolation is unavailable,
  report a rehearsal, identify the leakage and withhold claims of a
  blind comparison. Do not silently use a single shared conversation.

### Workloads and budget

Freeze a training set, development checks and a hidden evaluation set
using disjoint files and queries. Adapt the [corpus builder](experiments/12-profile-guided-improvement/corpus12.py)
to fresh inputs. Include matching and absent literals, regex counts,
output-heavy searches and ignore traversal. Fix the commands, seeds,
corpus hashes, warm file policy, thread count, output sink and weights
before tuning. Use one invocation of each case per workload bundle.
Report a second output-heavy weighting as sensitivity analysis.
Reuse the same reserve across revisions for comparability. Seal its
outputs and timings until the entire replay is frozen.

Set practical limits using a rehearsal on revision zero with disposable
edits and development inputs. Publish the limits before discovery.
Start with these budgets for the full study.

| Work | Allowance |
|---|---|
| Shared discovery | Up to five candidate changes and one integration, 90 active minutes |
| Establish B or C | 45 active minutes each |
| Maintain B or C | 150 active minutes each across the history, at most 20 per transition |

Pool unused maintenance time within each branch so an uneventful
revision is cheap. Include investigation, documentation, review,
repair and failed attempts. Record human and agent minutes separately,
model and token usage, billed costs where observable, and unattended
compute separately. Use the same clock rules, concurrency and compute
limits for both branches. If active time is unavailable, freeze an
equal measurable allowance such as tool turns and tokens in the
rehearsal. Mark unknown costs explicitly. Do not estimate human time
from machine time. Distinguish common evaluation work from validation
a maintainer actually requested.

## 14.2 — Establish several improvements

Profile revision zero on training inputs. Aim for two or three
independently measurable improvements in different regions. Prefer a
mix of a simple local edit and a conditional change whose justification
depends on a caller or representation. Record the predicted gain, the
observable behaviour at risk and a cheap way to check the mechanism.
Test each edit alone and in combination. Use the same development
acceptance rule in B and C, frozen after the rehearsal. Require
correctness and a benefit distinguishable from development noise.
Report rejected attempts and any shortfall in viable candidates.

Have B integrate the accepted edits and C retain the corresponding
reference paths and alternatives. Record any initial differences in
selected code, binary size, build costs and validation effort.
For C, link each condition to the smallest relevant source region,
test, measurement or proof. Distinguish a correctness requirement
from a workload prediction. A few lines of Markdown may be enough.

Freeze revision zero. Focus subsequent effort on maintaining this
cohort, including replacing an invalidated implementation of the same
idea. Keep unrelated new optimisations out of the primary comparison.

## 14.3 — Advance one revision at a time

1. Build and test A. Record any new behaviour, upstream failures,
   dependencies and changed interfaces. Deliver exactly this transition
   to both branches. Preserve the actual merge or application result
   before repair, including clean applications that fail tests.
2. Let each maintainer decide what needs review. Record its prediction
   and which prior evidence it used before running extra checks.
   Allow repair, switching to an existing alternative, reverting,
   suspending or retiring work. Record elapsed effort even when the
   final decision is to do nothing.
3. Run a common public gate on the proposed builds. Use relevant
   upstream tests, deterministic edge cases and differential checks
   against **this revision's A**. Check exit status, stdout, stderr,
   ordering, paths and errors. Document any normalisation such as
   volatile timing fields. Include binary data, unusual paths and
   nested ignore rules. Keep independent examples for intentional
   semantic changes. An upstream failure is a separate observation.
   Also compare C's reference path with current A. Agreement between
   two stale implementations would otherwise look like success.
4. Freeze the exact proposed and deliverable trees, tests and evidence.
   A failed change can be repaired inside the remaining budget. If
   unresolved, fall back to a checked subset or current A and charge
   all sunk effort. Never ship an old revision to preserve a speedup.
   If A itself is unusable, retain the step and costs, mark the common
   measurement gap and continue. Record recovery at later revisions.

Keep one row per improvement, branch and revision. Record code survival
(unchanged, adapted, replaced or removed), evidence (reused, rerun,
invalid or missing), disposition (active, suspended, retired or absorbed)
and cause separately. A clean merge and a useful optimisation are
different observations. Count textual conflicts, silent semantic
breakage, performance regressions, false alarms and missed invalidations.
Distinguish failures caught by the branch, by the common gate and only
by the sealed evaluation.

Require evidence for absorption. Identify the upstream change, check
whether it covers the same domain and measure the residual effect of
removing the local edit at that revision. Allow partial absorption.
Track exposure to edits in the affected code, callers and assumptions
as well as total revisions. Fifty clean merges through unrelated
documentation provide little evidence of resilience.

## 14.4 — Measure every frozen state

Use one pinned Rust toolchain, target, feature set, allocator policy
and job count, with the upstream lockfile at each step. Preserve
upstream profile changes across all three arms. Record effective flags
and any unavoidable toolchain transitions. Leave PGO, BOLT and
compiler-level searches out of this comparison.

- **Incremental builds.** Maintain a separate persistent Cargo target
  directory per branch, advancing in order from the preceding delivered
  tree. Use an explicitly incremental developer profile. Apply actual
  changes without rewriting untouched files. Keep repair and test
  builds out of these caches. Record no-op builds, rebuilt units and
  dependency invalidations. Charge initial population separately.
- **Clean builds.** At every revision build the shipping release from
  an empty target per arm, with downloaded dependencies cached. Use
  these executables for timing. For both build modes rotate branch
  order and record wall and CPU time, peak memory,
  text size, flags and binary hashes. Compare branches within each
  build mode. The two profiles measure different workflows. Repeat
  clean builds at fixed checkpoints to estimate variability.
- **Runtime.** After maintenance decisions are sealed, check all
  reserved outputs against that revision's A. Warm up, then run nine
  shuffled paired rounds per revision with pinned CPUs and quiet
  siblings. Interleave A, B and C on identical inputs. Save per-case
  samples, paired differences and spread. Investigate surprising
  changes with repeat and placement controls, without feeding the
  results back into earlier decisions. Preserve failures and noisy runs.

A hidden correctness failure earns no speed credit. Score a rollback
to current A for that state, flag the escaped defect and show how the
conclusion changes when excluding invalid states. This is accounting
for a hypothetical safe fallback. It does not undo an escaped error.
Report how long each defect persisted. Keep invalid and missing states
visible in every cumulative plot.

## 14.5 — When did the work pay back?

The primary result is a **cumulative comparison over the entire history**.
Plot B against A, C against A and especially C against B from revision
zero. Use equal deployment per revision as a stated scenario. Show
sensitivity to deploying only every fifth revision while still maintaining
every change. Do not infer production deployment frequency from Git dates.

For each pair, let X be the comparator and Y the candidate. Let
`t(X,i)` be the median time for one complete reserved bundle at revision
`i`. For `n` bundles per deployed revision, accumulate

```text
runtime seconds saved = n × sum over deployments of (t(X,i) − t(Y,i))
extra build seconds   = sum over builds of (build(Y,i) − build(X,i))
```

Compute bundle times within rounds before taking medians. Accumulate
absolute seconds, including losses. Report uncertainty by resampling
whole paired rounds within revisions, preserving the history and branch
pairing. This estimates timing noise on this history only. Give
single-build costs their own sensitivity range from repeated checkpoints.

Report separate ledgers for runtime, builds, validation compute, human
work and agent use. As an example workflow count one developer build
per transition and one clean build per deployment. Exclude extra
research repetitions. Show the break-even execution volume for each
pair under explicit time or price assumptions, including the upfront
investment. Vary the relative prices of labour, agent use and compute.
Avoid double counting overlapping waits. Report no break-even where
appropriate and show whether a crossover lasted. Never add tokens,
person-hours and CPU seconds without a conversion.

**Decision.** Did C earn back its extra carrying cost compared with B?
Identify individual cases where prior evidence avoided work or caught
a defect, and cases where a direct edit was cheaper throughout. If both
beat A and C adds no measurable value, recommend direct integration
for those changes. If scarce relevant upstream edits leave the comparison
unresolved, propose a second preselected history. Do not extend the
first one after seeing the result.

## Records

Commit each standalone piece under `experiments/14-software-evolution/`
with its aim, decisions, results and conclusions. Keep the sealed
material outside maintainer views until release. Retain the ordered
manifest, branch patches and parent identities, budget and event
ledgers, failed attempts, workload manifests, raw scores, build records
and a script that checks coverage and regenerates the cumulative tables.
Expect 51 upstream states and 153 branch states, including explicit
failure or fallback records. Keep a hash of each frozen state so the
evaluator can rebuild it without consulting a later branch tip.
Use ordinary Git, small scripts and readable records. Publish the
limitations of the replay alongside any recommendation.
