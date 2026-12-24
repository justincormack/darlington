# Experiment 15 — When a caller stops establishing a precondition

**Completed.** [Results and decision](experiments/15-conditional-evolution/report.md) · [Reproduction and audit](experiments/15-conditional-evolution/reproduce.md)

## Question

[Experiment 14](experiments/14-software-evolution/report.md) found no
shipping repairs across 50 upstream changes. Would retaining a reference,
a separate edit and explicit conditions help when a cleanly carried
optimisation actually becomes wrong?

## 15.1 — Freeze a targeted case

Use an independent, deliberately selected ripgrep history. Freeze
31 first-parent states from 431ea38 through 985394a (2021–22). The
evaluator chose the window around 009dda1, which makes a metadata
probe conditional. Keep this plan, the evaluator's later sources and
the other arm's decisions out of both maintainer contexts. This is
an enriched case study. Do not estimate the frequency of such failures.

Specialise the call to the local exclude-file loader in add_child_path.
When enabled, the original caller always probes .git. On stable,
readable local Linux trees with successful metadata for existing paths,
a missing file type then means no .git/info/exclude. Skip the nested
look-up in that case. Preserve ordinary CLI output, errors, ignore
precedence and worktrees. Exclude concurrent filesystem mutation,
inaccessible metadata and library Debug output. At the anchor, the
producer can also return None without probing. Demonstrate any wrong
answer directly against the current executable.

This is a narrower shortcut than 14's explicit NotFound check. Test
that stronger design separately as a preventive control. No discovery
claim. Freeze the workload hashes, budget and method first.

## 15.2 — Independent maintenance

A is upstream. B maintains a direct edit with normal tests, history
and comments. C retains the current upstream as a runnable reference,
reapplicable alternative and explicit assumptions. Give both the same
starting patch, rationale and gate. Alternate order. No future changes
or cross-arm communication. Allow automatic review policies, and at
most 15 minutes for setup and 15 for each intervention, 45 total per
arm. Use the same tools and model. Each may repair, drop or reselect.
Freeze proposed choices before reporting the shared gate's outcome.
No credit for a broken variant. Fall back to upstream if needed.
Keep the original shortcut as a separate diagnostic throughout.

Track automatic detection, manual intervention, blind spots, false
alarms, conflicts, stale evidence and delivered correctness separately.
Record whether the ordinary tests, the reused differential fixtures
and an independent two-file witness would catch the stale edit.
Measure time to a decision, time to validate it and opportunity cost
of fallback. Record session spans and tool counts as proxies. Human
labour and billing cannot be inferred from these.

## 15.3 — Validation and measured work

Use 14's toolchain, incremental and clean build protocol at all states,
with repeat clean builds at 0, 15 and 30. Keep tests and diagnostic
builds out of measured caches. Share gates for identical trees. Run
the workspace tests excluding optional PCRE2, CLI comparisons and
explicit expected outputs. Test default traversal, relaxed repository
detection and disabled exclusions. A deliberately stale binary is
never eligible for speed credit.

Freeze a small development tree and two separate deterministic
directory-heavy reserves. Check the status, stderr and exact bytes
before timing. Use one thread, warm local files, CPU 4, nine shuffled
paired rounds and the median of within-round sums. Measure the two
enabled cases with equal weight and the disabled case separately as
a control. Compare the default and relaxed calls individually. Run
the reserve after decisions are sealed. Cover a fallback and a
preventive implementation at the anchor even if neither is chosen.

## 15.4 — Account for the decision

Measure delivered cumulative benefit versus A and C versus B. Keep
build, validation, automated decision and elapsed agent costs visible.
Count one developer and clean build per state. Vary workload volume
and the conversion from elapsed session spans to machine seconds.
Use paired resampling within revisions and identical-binary controls.
Compare the loss from simply reverting at invalidation to the cost of
a repair. Report repeat and placement checks for surprising differences.
Distinguish observed results from hypothetical deployments. Commit
the aims, results and conclusions of each standalone piece under
`experiments/15-conditional-evolution/`.
