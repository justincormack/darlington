# Experiment 16 — Is it worth keeping a second implementation ready?

[Design](../../experiment-16-switching.md)

## 16.1 — Do the two search strategies cross over?

**Aim.** Find a real case where both choices are useful. Reuse
ripgrep from Experiment 15 with a different workload. In this
version upstream ordinarily buffers a directory search even when
a few large files dominate. An explicit --mmap enables file-backed
mapping. Both implementations are already available. This lets us
ask whether managing specialised source is even worthwhile.

On the [first upstream release](../15-conditional-evolution/data/builds/00-A-release.json)
the [exploratory pilot](data/discovery.json) gave median mapped /
default ratios of 1.406 on many small files and 0.820 on a few
large files. Binary detection can differ across read strategies.
Use explicit text mode throughout the comparison and assume immutable,
readable regular files. We ran the [pilot again](data/pilot.json)
with -a on the same training data.

| Training job | Files | MiB | R median ms | M via flag median ms | Paired M/R | M wins |
|---|---:|---:|---:|---:|---:|---:|
| Small | 1400 | 1.7 | 10.14 | 15.31 | 1.491 | 0/9 |
| Large | 6 | 60.1 | 11.63 | 10.44 | 0.898 | 9/9 |

**Decision.** Keep both choices for the experiment. The
[selector](schedule.py) combines times within each training round
using the announced fraction of large jobs. It keeps the current
choice if neither qualifies. The [schedule](data/schedule.json)
uses 10%, 95% and a borderline 80% chosen from the pilot. These
are constructed mixes. The [input identities](data/inputs.json)
fix both reserve pairs independently of the choice. The [host](data/host.txt)
is the same Ryzen machine as in 15. We reuse known releases to
measure mechanisms, with a deterministic script in place of fresh
maintainers.

## 16.2 — What has to be ready at a switch?

### Build and validation costs

**Aim.** Separate making an implementation available from choosing
it. A always deploys the upstream directory default R. Both source
policies use the [same edit](mapped.patch) for M. D chooses R or
passes --mmap to the same executable (F). The edit broadens the
existing auto-map choice only for explicit text mode on one directory.
The caller must guarantee a stable snapshot. This private build is
unsuitable for general deployment on mutable files.

[Build records](data/builds/) · [Preparation](prepare.py) ·
[CLI checks](validate.py) · [Results](data/checks.json)

Run R then M on the same path at each release, sharing Cargo's
dependency cache. Use offline locked release builds with eight jobs.
The developer test cache is separate. Count the current upstream
build and test as common infrastructure, including an immediately
available fallback. Charge each additional tree once per release.
These are measured preparation costs, with a cold start for R only.
They do not compare intrinsic compiler speed. Source identities match
across ways to recover each edit, so replay the measured preparation
costs against their actual demands. Treat cached hits as free of
recompilation and full retesting for all methods.

| Across five releases | Build s | Workspace and 13 fixtures s | Additional CLI checks s |
|---|---:|---:|---:|
| Upstream R | 21.93 | 20.60 | 0.150 |
| Additional M | 9.33 | 8.44 | 0.153 |
| Flag F on R | 0 | 0 | 0.150 |

All ten test runs passed 912 tests each through step 21 and 914
at 30, excluding optional PCRE2 as in 15. The 13 existing fixtures
matched. The job checks compare exact counts on short, empty,
unterminated, CRLF and long records, no-match status and missing-path
diagnostics. Traces confirm explicit overrides in both orders.
An initial assertion expected exactly four mapped files of five.
At 30, after a memmap2 update, ripgrep also reported a mapping for
the empty file. The check now allows either route for that file.
All four nonempty files used the required strategy on every release.
The output contract survived a change in the internal observation.

**Decision.** Test whether doing about 3.6 s of extra preparation
per release ahead of time buys enough at activation. Include the
roughly 30 ms flag check per release in the comparison.

### Cost convention and reserve protocol

[Integration and activation](switch.py) · [Five replays](data/runs/) ·
[Timing protocol](timed.py)

B commits the edit once, later reverting or cherry-picking the same
commit. C holds upstream and a separately applicable patch. At
release boundaries C prepares both versions. L uses the same patch
on demand, so it separates retaining the choice from preparing it
early. D verifies the flag on upstream once per release. Give all
policies the same cache keyed by source and release, the same
upstream fallback, and a fresh canary on each actual deployment.
Initial Git checkout and the experiment's source comparisons are
outside the clock. Count merges, patch applications, Git updates,
hashing the selected binary, running the canary and atomic manifest
replacement. No restart of a running service is involved. Rehearse
a stale delivery separately at the end of each replay.

Take medians of replay totals. Charge the additional build and
validation once to the period where each method needs them. Count
actual foreground switch work separately from work at releases.
The common upstream costs cancel. Include pilot cost separately as
a shared discovery sensitivity. No labour price is inferred.

Compare each distinct executable and flag combination on the same
two reserve pairs. Use one warm-up and nine shuffled paired rounds
per release and input, pinned to CPU 4 with warm files. Score each
period by weighting the median per job by its announced case share
and giving the two reserves equal weight. Vary jobs per period.
Compare with both fixed choices and a caller using the class of
each job. Keep any discrepancy between training and evaluation.
