# Experiment 12 decisions

Before collecting profiles, carry joined from 10 as the unaided grid
choice. Expect the dense guard to dominate the primary improvement and
the separate traversal to matter most under contrast. Reconsider the
combination if update time is small or the additional path hurts the
other traffic. Look for inlining and branch order changes under PGO.
Do not pursue another reduction unless query costs persist across layouts.

On ripgrep I would first try reducing allocation or copying in formatting
frequent matches. I expect file opening and traversal to limit sparse
queries and would leave the search engine alone. Change priority if
profiles put little weight on formatting, or show a repeatedly paid
cost shared across request classes. Keep a no-change option.

## Grid pilot

Use equal weights across two training shapes and all callers, 64 actual
streams per process. Development uses q8 controls, the plan fixes fresh
cases. Keep joined as C. On primary the scheduled stride-one update
accounts for about 45 µs per weighted stream by itself. The external
paths remain expensive. PGO selected scan fall-through at the Borrowed
match under primary and external fall-through under contrast. Try one
cold_path at the start of the external arm as H to recover the first
decision. Predict no robust gain from that hint in isolation, larger
gains from C and a smaller incremental PGO benefit on C.

## Grid freeze

Score the predeclared 36 cases and weights. Retain C as joined because
the primary gap to G was small and joined helped under contrast. Keep
E and G for attribution. BOLT uses hfsort and ext-tsp plus splitting
on one parent placement per compiler setting. Compare each with its
own relocation-enabled parent and keep A/B as prerequisite controls.
Expect C to beat A, the hint to matter little and the PGO and BOLT
effects to depend on placement. Measure, do not choose offsets.

## Ripgrep inputs

Use regular Rust files from leaf directories of compiler, library and
src. Exclude symlinks, empty files and repeat byte sequences. Partition
whole surviving directories greedily, balancing file and byte counts.
Two training partitions plus development and three reserves have
799 files apiece. Treat hit and deliberate miss equally within the
literal class. A training cycle is 40 requests. Freeze the corpus and
commands before sampling. Use default traversal, a warm page cache and
single-threaded, block-buffered non-terminal output to /dev/null for
timing. Separately collect complete output through a pipe.

## Improvement session

Try H, a guard before constructing printer hyperlinks, using the exact
empty-format condition, and I, lazy creation of ignore matchers for
absent rules. Retain existing probes, precedence and diagnostic paths.
Predict H mostly helps output, I may be too small to keep. Integrate
only if both have useful development evidence. Check output with active
links and tests for nested ignore rules before selecting.

## Integration decision

Development H/A 0.904 and I/A 0.973 with no individual loss above
5%. Try the single integration of H and I as C. Keep both ablations.
Predict the path guard will dominate on output-heavy searches and
the small gain from I may disappear. If C is within 5% of H without
a material regression versus A, keep C for the factorial comparison.
D uses the same training requests as B. Try the matched BOLT controls
for A and D. Separately perturb C versus A and B versus D link layout.

## Initial application freeze

Integration C/H 0.965, C/A 0.878. Keep both changes. Predict primary
D/A below 0.90, interaction near one and BOLT effects uncertain.
Retain the unmodified BOLT controls and the deployment candidate D.
For the later revision test, after developing the two patches we found
upstream 7fa391dd8c628db7e3689267a877dbf67bf7138c independently adding
the empty-format test to the standard printer. Isolate this three-line
change on the pin. Expect our standard hunk to become redundant.

## Before shifted training

The first reserve made both printer paths important. Recheck number
of matching files, readlink calls and actual output volume on new
training before revisiting the source. Expect no repair for a higher
frequency of output and little PGO transfer penalty. Keep the matched
A parent and retrain layout, then collect a new profile on the newly
trained D parent. Follow up materially if the enabled hyperlink case
becomes common or logging and writer semantics change.

## Shift freeze

Shift training printed 8,743 lines, with 5,504 readlink calls in A,
and counts matched 315 files. Kernel cycles for output fell from
82M to 49M in the separate A and D probes. Keep C unchanged. Expect
a larger gain than the first primary comparison, with the direction
of the smaller retraining effects uncertain. Compare Y and Z against
B and D respectively and retrain layout on Ar and Zr.

## Revision freeze

Backport just 7fa391dd8c628db7e3689267a877dbf67bf7138c onto 15.1.0
as R. Use its standard printer as-is, including upstream's decision to
skip canonicalisation even with debug logging. Keep the two other
printers' guards and lazy ignore builder in T. One patch hunk conflicts.
Predict R already avoids A's path cost on printed lines, leaving counts
to benefit from T. Expect T/R closer to one than C/A. Regenerate S and U
on the original primary training data. Keep the revision comparison
to the compiler factorial after the small matched BOLT effects.
