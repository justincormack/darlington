# Experiment 25 | Pilot registration

Started 2026-12-25 21:59:30 UTC (host clock). One investigator session, at most
75 minutes preparation through proof construction, 45 minutes further host work
for pilot and build checks within that envelope. One unrestricted calibration
session up to 180 s. Up to four physical cores for setup, one per timing run.
Stop after scan and at most one alternative. Investigator inference and active
typing time unavailable. Bound setup by elapsed intervals including design,
diagnostics, recording and waits. No inference to CPU or human time conversion.
Use the installed pinned Lean toolchain, leanc -O3, one native thread, no parallel scan.

Use segmented scan with equal-length Array UInt64 and Array Bool, any size,
including shared inputs. No assumptions about reset locations. Test serial
fresh full, reduced reservation and in-place traversal, different reset
expressions and grouping. Reserve **all in-place arithmetic masking** and
**all grouped reduced-reservation post-add reset** interactions before proof
development. Also reserve group width 7 across strategies as a parameter
control. No pilot samples from these cells. Require at least 75% of further
legal configurations instantiable with no new manual proof. Require at least
100 linked computations projected within 20 minutes of host work, three
lowered strategies, regime-dependent competitiveness, one competitive with
the unrestricted comparator, and a confirmed interaction. Use 5% equivalence
relative to fastest median. An interaction requires a ratio of ratios outside
[1/1.05,1.05] with the same direction on fresh inputs. Use shuffled paired
steady-state rounds after warm-up and median within-round ratios, separate
confirmation seed, check sibling activity. Report placement sensitivity.
Use independent native evaluation against a scalar oracle including short,
boundary and wrapping cases. Pilot seeds 11/13, development 17, training
101–199, independent confirmation 201–299, reserve 301–399. No pilot results
fed to scored sessions. Keep working binaries under .lake/e25.

## Freeze after second pilot

U is post/pre/mask/scale × full/half/zero/reuse × widths 1–12, plus
post/pre/mask/scale × direct write/skip (width one only). No run-time
selector. Also test zero width as a rejected grammar input. Apply the held-out
rule to mask on every in-place path including both direct paths. Apply
reduced to half and zero, grouped to widths above one. Width seven controls
exclude those interactions. Freeze Engine, Family and gen before those tests.
Allow 90 s for repairs. Keep the original starter and ordinary lemmas for
all. Include the calibration result in the competitive reference, equally
hidden from all searches apart from the admitted direct algorithm in U.
Report separately how much was gained simply by adopting it.

For I/T use two isolated fresh sessions with 260 seconds each for a 36-worker
cohort. Use training seed 101, one best linked representative per strategy
and width band where possible, include both direct decisions, fill by fastest
remaining distinct fingerprints. Use target order shuffled with seed 2525
for I, best-first for T and L. Check at 1/5/10/20/36 in the submitted order.
Permit general automation in every arm. Report partial coverage at timeout,
no second batch. Check F on all 200 too. For comparison use cold first
materialisation and separate checked batch cost. Include failures.

## Scored sequence and resource accounts

Three blocks. Deadlines in seconds of cumulative campaign allowance
140, 165, 190, 215, 240, 265, 300. Short checkpoint 70 on request one.
Keep 75 further seconds for extension (20% of 375). Use one CPU per session.
Keep inference as a separate outcome, no token conversion. Physical training
shared among dense arms. One representative per graph (lowest id) in index
order plus the starter. Charge the actual setup and measurement seconds,
including generation and fingerprints, to each consumer. Reveal only each
current request. Use an initial 30 s debit against dense session clocks for
this work. Recompute deadlines if actual costs exceed the debit. For A and
B run three fresh CLI sessions each. In C and D selection and certification
are deterministic given the stream, no agent required. A records complete
sources, B proves named definitions against the frozen binary. Retain successful
submissions across requests. Automated nomination at reveal and deadline
uses fastest trained eligible verified portfolio member, including starter.
If an agent exits early continue unchanged with the standing policy.
Report deadlines missed separately from successful fallbacks. Keep matched
proof solutions and calibration source out of the packets.

Use campaign.py jobs in order, shifted lengths for confirmation and reserve.
Train on 111–113, confirm 211–213 and evaluate on 311–313. Weight classes
equally by geometric mean within-round time ratios to starter after warmup.
Competitive reference is best eligible of starter, independently compiled
calibration and the 17 second-pilot choices, frozen before scoring. Apply
5% margin per request. Exclude unqualified submissions. R5 caps newly
allocated array backing slots over a call at n, retained 4x spare input.
Count empty reservations, growth and detaches. Unknown is ineligible.
R6 limits reachable code to 2970 bytes including fallback, exported wrapper
and local helpers through the shared runtime ABI. No input-dependent
dispatch outside the measured call. Classify R7 by three retained and
one consumed class. Score extension separately on R7. An independent
fresh extension session can propose a replacement in ordinary Lean with
the relevant evidence for each arm. Keep the standing submission if the
new one fails training. Do not substitute based on reserve.

Cold account adds construction to method costs, no favourable extrapolation
when setup or authoring is joint. Clock intervals UTC 21:59:30–22:01:53
common registration, starter, checker packet and CLI setup. 22:01:53–22:03:02
generator design including discarded cursor experiment. 22:03:02–22:04:13
invariants and binding checker. 22:04:13–22:05:09 shared pilot measurements
and diagnosis. 22:05:09–22:05:48 joint implementation and proof adaptation
charge to all dense arms. The concurrent calibration session is common
study work and specifically a prerequisite of the expanded family. Include
its elapsed time once on the cold critical path. Further evaluator, packet
and report construction are study costs. These are elapsed bounds including
waits, not estimates of human effort. Preserve a marginal view with the
existing infrastructure. Additional CLI budget for transfer up to 100 s per
condition. No general pruning trial without a reproducible property.

## Bounded follow-ups

For description, compare all 200 on three confirmation seeds with one
canonical worker per fingerprint on reserve. Count a worker as confirmed
when the median of three ratios to the eligible best is within 5% on
both splits. Require removal losses above 5% in both splits. Group by
direct decision or grouped storage and reset lowering (post/pre or
mask/scale) for a second removal view. Replay systematic index order,
random order, round-robin by strategy and local greedy (next closest
configuration to current training leader by differing axes then width).
Show counts 1/5/10/20/50/100. These are descriptive policies, no new agents.

Extension packets continue the last training decision with a fresh 75 s
agent per workflow and block. New decision for knowledge transfer is
all resets, retained spare arrays, one session per condition at 90 s,
same four-worker portfolio, hidden seeds 381 and 382. Predictions only,
suggested extensions unevaluated. No inferential claim from one pair.

Test the observed backing-store constraint prospectively on a separate
held-out caller. At 12,289 words with retained input, required bound n,
predict that only full reservation is safe for a caller with spare capacity.
Compare that conservative ranking/filter against unpruned on both 4x and
exact capacity and evaluate lost opportunities. This is an empirical
policy, not permission to skip the actual resource check.
