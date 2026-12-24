# Experiment 12 — Spending an optimisation budget on ripgrep

[Plan](../../experiment-12-profile-guided-improvement.md) · [Grid pilot](grid-report.md) · [Decisions](NOTES.md)

## 12.3 — What is worth changing?

**Aim.** Use the pinned 15.1.0 command line application to test whether
profiling changes our priority. The prior was to reduce formatting copies.
We used the release profile, locked dependencies, x86-64 Linux, system
allocator, one thread, normal file traversal and regular block-buffered
output. [Inputs](data/corpus.json) were frozen at a2e93c4. Each partition
contains 799 distinct .rs files from the Rust 1.85.0 source tree, grouped
by leaf directory. The [manifest](data/corpus.csv) identifies each file.
We exercise source search in a nested checkout on warm storage. The
mixes are hypothetical. Ancestor rules, depth and traversal costs matter.

Measure process launch through exit. Before timing compare full output
bytes, stderr and status on the same tree. Use /dev/null for timed output.
Sample one request per query and arm in shuffled order per round.
Discard five rounds and retain nine, using the grid scoring convention.
A primary training cycle has 12 literal hits, 12 deliberate misses, 10
regex counts and 6 requests printing frequent matches with line numbers.
Train B on this sequence. Timings exclude profiling and tests.

| Training request | A median ms | B median ms | A kernel cycle fraction | A readlink calls |
|---|---:|---:|---:|---:|
| Literal | 12.35 | 11.70 | 76% | 38 |
| Miss | 12.18 | 11.78 | 76% | 1 |
| Regex counts | 14.27 | 13.86 | 75% | 1,155 |
| Frequent output | 19.79 | 19.12 | 74% | 4,330 |

[Baseline](data/baseline-cases.csv) · [Sampling](data/train-hot.csv) ·
[Cycle counts](data/train-stat.csv) · [System calls](data/train-syscalls.csv)

PGO saved 3.9% on the weighted training time. Twenty profiled launches
per query gave 2,660–5,115 user samples per arm and query, including
unknowns. matched_dir_entry accounted for 5.4% of A literal user samples,
malloc 5.0% and memmove 4.4%. Even eliminating a 5% user cost entirely
might save only about 1.2% overall given the cycle split. Samples are
approximate guides. The separate perf stat probes include kernel cycles.
The strace runs supply counts only.

**Priority change.** Investigate repeated path resolution first. Even
without hyperlinks the printer constructs a cached canonical path on
first use per matching file. Interpolator.begin then discards it for
empty formats. The frequent-output run emitted 14,046 lines. The likely
driver is files with matches and path depth. The 7.6 ms gap to a miss
includes all additional output and matching work. Removing the whole
gap would save about 8% of primary time from that class alone. Test the
empty-format condition before constructing the value and keep debug
logging, active hyperlinks, headings and errors intact.

Second, test lazy construction of private ignore matchers. The literal
case made 2,283 statx calls, 2,270 unsuccessful. Ignore file probes
include .gitignore, .rgignore, .ignore and info/exclude. We cannot
assume absent files. Keep the probes and avoid building empty matchers
when no candidate exists. Expect a smaller benefit across all queries.
Leave BOM sniffing alone despite a three-byte read per file. Buffering
could change read-ahead and error behaviour. No call boundary or branch
hint has stronger support than these two opportunities.

### Reproduce

Use the [setup](setup.sh) and environment commands in the grid report.
Run `python3 corpus12.py`, `python3 app12.py baseline`,
`python3 app12.py pilot`, `python3 hotspot.py train A B` and
`python3 app_measure.py baseline`. Keep the same paths for path-sensitive
measurements. Commands are in [corpus12.py](corpus12.py). Private
outputs use `../../.lake/rust12`. The compiler and BOLT profiles serve
different purposes and are regenerated separately.

## 12.4 — Improve the profiled boundaries

**Aim.** Remove useless work while preserving search results. Two
individual implementations and one integration consumed three of the
five attempts. No hints were justified.

- [H](patches/hyperlink.patch) checks the interpolator's fixed format
  before asking for the path in the standard, summary and path printers.
  An empty format makes begin return inactive regardless of values.
  At debug log levels preserve path construction and its possible
  diagnostics. A non-empty format still uses the original writer checks.
- [I](patches/ignore.patch) constructs the private ignore builder on the
  first eligible filename. Preserve existence checks, Windows behaviour,
  error handling and addition order. With no eligible names these matchers
  have no rules. Gitignore.matched short-circuits on empty before using
  the root. The substitute has an empty root, so this equivalence is
  scoped to the internal matching callers. Revisit if exposing its path.

On [development](data/rg-dev-score.csv) H/A was 0.904 and I/A 0.973.
The [integration trial](data/rg-integration-score.csv) gave C/H 0.965,
C/A 0.878 and D/C 0.971. Retain both. Each patch and the combination
passed 1,165 upstream tests with three ignored. The [extra checks](edge12.py)
run the final executable on 18 cases, including nested ignore files,
Unicode, invalid bytes, active OSC 8 links, long lines, binary handling,
status and /dev/full. The reference failed comparison with itself
when JSON durations were included. Drop just elapsed and elapsed_total
from the parsed statistics. Compare the other JSON values and order,
and exact bytes on the other requests.
