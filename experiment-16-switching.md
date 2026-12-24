# Experiment 16 — Is it worth keeping a second implementation ready?

**Completed.** [Results and decision](experiments/16-switching/report.md) · [Reproduction and audit](experiments/16-switching/reproduce.md)

## 16.1 — Establish two useful implementations

Follow [15](experiments/15-conditional-evolution/report.md) with
repeated changes of preference, holding correctness fixed. Use the
same ripgrep history, deliberately reusing five states (0, 2, 15,
21, 30). They cover a change to mapping on 32-bit systems, the
ignore change, dependency updates and an update to memmap2. The
host is x86-64. This is a scripted comparison of maintenance
mechanisms. There are no blind human or agent decisions to price.

Use single-threaded fixed-string counts on immutable readable ASCII
directory snapshots with ordinary regular files. No concurrent
truncation, binary detection, transcoding or output-order freedom.
R is upstream's buffered directory search. M changes the default
for an explicit text search on a single directory to permit mapping.
Preserve the explicit opt-out. M is a private job build under the
stability contract. Include the same choice on the unmodified binary
via --mmap. If that suffices, say so.

Qualify on separate small-file and large-file training trees. Select
from the measured cost of the two calls and the announced class
proportions, requiring a 3% median improvement and a win in at least
seven of nine pilot pairs. Otherwise stay put. Start with R. Freeze
18 epochs with independent workload and release schedules before the
reserve run. Include inactive releases, returns within a release,
a near-boundary mix and an active choice spanning a release.

## 16.2 — Restore, retain and validate

Compare the same sealed choices with different ways to supply them.

* A always runs current upstream.
* B integrates the edit in ordinary Git history. Revert it or recover
  it by commit ID. Carry active work across releases by merging.
* C keeps a current reference and an independently applicable patch.
  Prepare and check both alternatives at each release. Select the
  corresponding verified delivery at each switch.
* D uses one upstream binary and changes the caller's flag.

Allow B the same immutable build cache and test results as C whenever
the exact delivery is already available. Charge first use to B,
including a cold return after a release. Separate source operations,
preparation, validation and switch latency. Use measured shared
release/implementation costs for identical work. Include a lazy C
control to separate retention from eagerness. Compare a failed
activation and actual fallback in a separate drill. Exclude this
drill from normal deployments. No deliberately invalid delivery
receives speed credit.

## 16.3 — Evaluate and decide

Build ordinary locked releases, record identities and check current
tests, exact CLI results and the observed read strategy. Test empty
and short files, long lines, counts, absent matches, explicit overrides
and errors. Keep costs and validity scoped to this workload.

On two unseen pairs of trees, compare all choices with one warm-up
and nine shuffled paired rounds on CPU 4. Record sibling activity,
distributions, actual choices, achieved benefit and losses relative
to fixed choices and perfect knowledge. Report the value of switching
after builds, tests and restoration costs at different job volumes.
Distinguish work moved in advance from work saved. Compare a caller
that knows the class of each request. Decide what to keep, and what
would warrant a more elaborate mechanism.
