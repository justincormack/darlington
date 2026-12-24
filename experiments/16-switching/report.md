# Experiment 16 — Is it worth keeping a second implementation ready?

[Design](../../experiment-16-switching.md) · [Reproduce or audit](reproduce.md) · [Decision](#decision-and-next-test)

**Preparing the alternative early mattered more than how its source
was kept.** In a scripted ripgrep replay, prebuilding from either
a Git commit or a retained patch cut the longest modelled switch
from about 3.7 s to 19 ms. It cost an extra 3.6 s of preparation
at a release where the alternative went unused.

**The benefit of switching failed to replicate.** Changing the
existing --mmap flag saved 6.2% of search time on the first set of
files and cost 1.5% on a byte-identical second set. The [follow-up](#164--does-the-result-survive-a-fresh-copy)
crossed the binaries and files. The change followed the files.
The preparation result held in both runs.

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

### How much did retention buy?

[Events](data/events.csv) · [Replay totals](data/runs.csv) ·
[Medians](data/cost.csv) · [Calculation](account.py)

Each replay had nine workload switches and five releases including
initial installation. Four switches went back to R. Of five moves to
M, the first integrated it, two restored it on a new revision and
two restored it on that same revision with a cache hit. M remained
active through the dependency update at step 21. At step 2, M was
never needed. All four B cherry-picks and all four reverts restored
the expected source unchanged in every replay. The selected versions
of args.rs did not change upstream. The two inactive release changes
before the first restoration offered little integration resistance.

The common releases cost 42.68 s including tests. The table excludes
that amount. All times are seconds. The last two columns include
preparation at first use if it fell on a switch. Each column is a
median over five replays. The build and test charge is shared across
replays, so the spread does not measure compilation variability.

| Policy | Source | Activation | Extra preparation | Total | Nine switches | Longest switch |
|---|---:|---:|---:|---:|---:|---:|
| A upstream | 0 | 0.092 | 0 | 0.092 | 0 | — |
| B Git on demand | 0.148 | 0.253 | 14.353 | 14.753 | 11.048 | 3.671 |
| C patch in advance | 0.080 | 0.255 | 17.921 | 18.255 | 0.162 | 0.019 |
| L patch on demand | 0.062 | 0.255 | 14.353 | 14.673 | 10.986 | 3.658 |
| D caller flag | 0 | 0.256 | 0.150 | 0.406 | 0.163 | 0.019 |
| G Git in advance, supplementary | 0.106 | 0.253 | 17.921 | 18.281 | 0.163 | 0.018 |

**Control added after the primary replay.** Could direct Git history
support the same readiness? [G](eager_git.py) reconstructs B's exact
commit and cherry-picks it without committing in a preparation tree
at each later release. All [five runs](data/eager.csv) reached the
same trees as C. G and C moved about eleven seconds of work away
from switches. Their extra preparation at the idle release cost
3.57 s. On-demand B and L paid almost identical costs. Two warm B
returns took about 24 ms each including source restoration. Preparing
from Git gave the same practical readiness as retaining a patch.

The separate [fallback drill](data/drill.csv) deliberately offered
a step 21 binary at step 30. In all 20 trials the digest check
rejected it and left the active manifest untouched. We then actually
activated the current R fallback. Median rejection took 15.0 ms,
recovery 17.7 ms and combined time 32.8 ms. This covers local hash
checking, a tiny CLI canary and a manifest change. It says nothing
about network distribution, detecting silent logical mistakes or
restarting a service.

**Conclusion.** Readiness can matter even if it increases total work.
Build and retest policy explained most of the difference. A patch and
a commit ID carried the same edit successfully. Keep D in the runtime
comparison because it also avoided the second build and test suite.

## 16.3 — Did switching pay on the first copy?

[Inputs](corpus.py) · [Raw trials](data/timings.json) ·
[Per class](data/cells.csv) · [By period](data/epochs.csv) ·
[Scoring](score.py) · [History totals](data/benefit.csv)

**Aim.** Measure the value of changing the read strategy. Each
CLI invocation counts lines containing MARKER and sorts by path.
The generator independently computes the expected filename and
count output. All three ways of invoking ripgrep matched those bytes,
exit status and empty stderr for all 20 release/input pairs.
Sibling CPU 12 was active for 3 of 837 ticks in timed rounds.

For a job drawn from each of the 18 announced mixes, sum expected
time across the history. These totals weight per-class medians on
the two reserve pairs. Positive savings favour the proposed choice.

| Choice | Total ms | Saving vs R | Saved ms [95% paired interval] |
|---|---:|---:|---:|
| Always upstream R | 257.74 | — | — |
| Always mapped M | 287.66 | −11.61% | −29.92 [−34.16, −27.27] |
| Always mapped via flag F | 287.45 | −11.53% | −29.71 [−33.56, −27.63] |
| Switch source by period | 242.45 | 5.93% | 15.30 [13.20, 16.48] |
| Switch flag by period | 241.68 | 6.23% | 16.06 [13.85, 16.87] |
| Choose flag per job given its class | 235.97 | 8.45% | 21.77 [19.38, 22.59] |

At step 15 the linked ArgMatches::searcher grew from 1,480 to
1,551 bytes and from 16 to 17 static is_present call sites in M.
The [inspection commands](reproduce.md) use the actual R and M
releases. The edit adds a policy check around an existing operation.
The traces confirm which route ran. We did not try to attribute
small timing differences to this code or to placement.

The flag saved 0.77 ms [−0.86, 1.79] relative to source switching.
This cannot establish a speed difference. The intervals resample
paired rounds within each release and input 5,000 times, using
the same draw for repeated periods. They cover measurement noise
on these snapshots only.

**Decision quality.** The selector agreed with the faster of R and
M, and separately R and F, on all 18 period estimates. Several
reused the same measurements. Most mixes were deliberately far
from the crossover. At 80% large jobs the pilot predicted M/R of
1.004. The rule held M because the difference was too small to
trigger a change. The reserved ratio was 0.954. Starting in R
instead would have missed this saving. An accurate estimate of
the decision boundary remains an open question.

![Choice by workload and costs before and during switches](switches.svg)

### Does a real mixed batch support the model?

After seeing the individual trials we ran a [supplementary batch](mixed.py)
at the borderline period, step 15. In each round we shuffled 16 large
and four small jobs, equally split across the two reserve pairs, and
ran the same sequence with all four policies. The caller's timer
included choosing a flag from the already known class. It paid no
cost to inspect a tree to discover its class. Sibling activity was
7 of 988 ticks. See the [raw batch](data/mixed.json) and [paired
ratios](data/batch.csv).

| Policy | Median batch ms | Median paired saving vs R | Faster pairs |
|---|---:|---:|---:|
| R | 285.56 | — | — |
| M | 278.30 | 3.00% | 8/9 |
| F | 278.95 | 2.19% | 9/9 |
| F only for large jobs | 253.04 | 11.41% | 9/9 |

The first mixed run supported the ranking. The 4.6% estimated source
saving shrank to 3.0% on this run. At the scale of the whole
history, per-job choice saved about 5.71 ms more than the period
flag for 18 searches. That leaves roughly 0.32 ms per invocation
for extra classification work before losing the advantage.

### How many jobs recover the extra work on this copy?

[Payback scenarios](data/payback.csv) use equal jobs per period,
the median policy total above A and the measured saving over 18
periods. Include all nine switches. The pilot sensitivity adds
0.704 s of measured training invocations including warm-up.
It excludes workload construction, the exploratory run, authoring
and human or agent time. Neither column estimates total project cost.

| Method | Extra s | Jobs per period | With pilot | Net s at 1,000 jobs per period |
|---|---:|---:|---:|---:|
| B Git on demand | 14.66 | 959 | 1,005 | +0.63 |
| C patch in advance | 18.16 | 1,188 | 1,234 | −2.87 |
| L patch on demand | 14.58 | 954 | 1,000 | +0.71 |
| G Git in advance | 18.19 | 1,190 | 1,236 | −2.89 |
| D caller flag | 0.31 | 20 | 64 | +15.75 |

Net time excludes the pilot. At 1,000 jobs the measured B and L
margins are smaller than timing uncertainty. At 100 jobs only D
recovers the measured costs. At 10,000 jobs all five do. These are
volume scenarios. A strict activation deadline could justify
preparation even where it consumes more total machine time.

## 16.4 — Does the result survive a fresh copy?

**Aim.** Check reproducibility by running the procedure from a clean
export in a fresh directory. Rebuild everything, generate independent
files with identical names and byte digests, keep the original
training evidence and decisions, and repeat all measurements. This
follow-up was prompted by verification. The first run remains intact.

[Repeat records](repeat/) · [Costs](repeat/cost.csv) · [Times](repeat/benefit.csv) ·
[Period estimates](repeat/epochs.csv) · [Batch](repeat/batch.csv)

| Measure | First copy | Fresh copy |
|---|---:|---:|
| Longest B switch, including paid preparation | 3.67 s | 3.65 s |
| Longest C switch | 18.8 ms | 18.5 ms |
| Saving by switching source | 5.93% | −2.55% |
| Saving by switching flag | 6.23% | −1.49% |
| Saving by class-aware caller | 8.45% | 0.08% |
| Faster period choices | 18/18 | 9/18 |
| Mixed batch, class-aware vs R | 11.41% | −0.91% |

All ten builds passed again and preparation costs remained close.
Buffered reads now won every period estimate. Switching the flag
lost 3.28 ms over the history [2.18, 6.15 ms lost]. The class-aware
saving was 0.17 ms [−2.87, 1.40]. **None of the five switching
policies has a positive [payback](repeat/payback.csv) on this run.**
The narrow intervals within a file population understated the
uncertainty relevant to deployment.

### Cross the executables and file populations

At step 15, each pair of R builds and each pair of M builds had
different full hashes and identical .text hashes. Run both sets of
binaries against both sets of files in shuffled order. Check the
input digests first. After one warm-up, [15 rounds](data/cross.json)
gave the following [median paired F/R ratios](data/cross.csv).
Both strategies in this contrast use **the same executable**.

| Job | First binary, first files | Fresh binary, first files | First binary, fresh files | Fresh binary, fresh files |
|---|---:|---:|---:|---:|
| Small reserve 1 | 1.436 | 1.422 | 1.449 | 1.446 |
| Large training | 0.844 | 0.853 | 0.871 | 0.879 |
| Large reserve 1 | 0.850 | 0.825 | 0.967 | 0.984 |
| Large reserve 2 | 0.864 | 0.865 | 1.016 | 1.055 |

The training advantage persisted. On large reserve 2 with the
first executable, buffering fell from 15.42 to 11.26 ms while
mapping fell from 13.32 to 11.44 ms. There were no major faults
in the measured [crossed runs](cross.py). Minor fault counts within
each strategy were similar across copies. These observations leave
the precise cause unresolved.

### Hold the executable and pathname fixed

Create six more copies of large reserve 2 with the same generator.
Rotate hard links to all eight file sets through the same directory
name so each invocation sees exactly the same paths and bytes.
Using only the first upstream binary, [15 paired rounds](data/copies.json)
per set gave [median F/R ratios](data/copies.csv) from 0.859 to
0.997. The original two copies were at opposite ends. The six new
copies fell between them. Mapped reads on the second set were now
effectively tied with buffering. The exact sign near parity is
unstable. The substantial difference in the *size* of the advantage
survived both controls.

**Conclusion.** Byte identity, warm files and quiet siblings were
insufficient controls for this decision. The observed dependence
on the file population cannot distinguish cache state, physical
memory layout, filesystem effects or other correlated factors.
This changes what should be retained from the experiment.

## Decision and next test

**Keep the ability to switch. Recheck the preference on the deployed
files.** The existing flag supplies the choice with one executable.
Retain the immutability requirement, the canaries, the paired
measurements and their file provenance. Keep buffered directory
search as the default here unless measurements on the intended
snapshot justify mapping. File counts and sizes alone would have
recommended switching on the second copy when it cost time.

For a change that requires another binary, price preparation against
the activation deadline and the chance of non-use. Here it moved
about 10.9 s off the switch path for about 3.5 s more total work.
Git history sufficed to recover this edit on unchanged lines. That
says little about a costly repair in evolving code. A general system
for persistent alternatives is hard to justify from this case alone.

**Next experiment.** Test how cheaply a performance decision can be
revalidated on the actual snapshot. Compare a fixed default, a rule
trained elsewhere and a small local calibration. Reserve independent
file populations as well as new contents. Randomise creation order
and test repeated reads, fresh copies and hard-linked aliases.
Hold back jobs on the same snapshot to measure how long calibration
remains useful. Charge sampling and wrong decisions. Look for an
observable cause of the copy sensitivity before proposing another
classification rule.
