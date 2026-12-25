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
