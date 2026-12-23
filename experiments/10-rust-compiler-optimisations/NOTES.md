# Decisions before evaluation

## 10.1

09 predicts a vector rectangle reduction at O3 and ordinary release,
scalar at O1 and Os. Expect O2 to vectorise too. Test by switching off
loop vectorisation. Expect cloned validation, residual checks, and
more out-of-line iterator machinery at explicit O3 than release as
in 09. Look for a stride-one guard and vector saturation, both uncertain.
Use the recycled Borrowed path at b621d33. Keep the 27 cases in the
[plan](../../experiment-10-rust-compiler-optimisations.md) for 10.6.

## 10.2

O3 uses two pairs, then a horizontal sum and scalar tail. Try four
scalar lanes over exact chunks. If loop suppression loses the packed
adds, try explicit SSE2 to isolate control of that decision. Expect
little benefit over the original at O3.

The four-lane loop retained 40 packed add sites with loop vectorisation
off, versus four in the reference. Disable SLP as well to test this
dependency. Try SSE2 for a direct expression of the two pairs at O1 and
with both vectorisers off. Check for further unrolling at O3.

## 10.3

The O3 update selects a fragment on every ID. Compare splitting only
the update with splitting both traversals. Expect simpler transition
logic to matter most for dense distinct inputs. Keep one marks vector.

## 10.4

The two update loops each check both marks and cells. First expose
equal lengths with a slice of the freshly allocated marks. Then bind
the words and exclusive cell slice in a private checked value. Expect
the former to merge checks and the latter to leave at least one.

Equal removes one O3 check per first visit. The paired stream effect
changes sign across placements, with update medians spanning 115–134 µs
versus 131–150 µs. One remaining check executes per occurrence even
in release. Test a private validated value, then use one local assumption
as a diagnostic to measure the remaining opportunity. Require a robust
additional benefit to consider retaining unsafe code.

## 10.5

O3 leaves the scan scalar. Try a single step-one guard, keeping the
fallback. Os has one shared 30-byte Copied::fold for rows and queries
where O3 inlines the reduction. Ask whether a no-inline sum_words
keeps O3 vectorisation but recovers some of the sharing.

## 10.6

Challenge base, lanes, share, split, equal and dense with equivalent
changes to iterator spelling in all three kernels. Use the same edits
on a combined safe version (equal plus dense). Expect to retain
sharing, a contiguous path and separate traversals. Watch for changes
in inlining, unrolling and placement. Test the combined source for
interactions before freezing the final comparisons.

### Frozen evaluation

Use the unedited source hashes in the ref, sum, split, equal, scan
and edit build tables. Compare base, lanes, split, equal, dense and
joined (equal plus dense) at explicit O3 and ordinary release. Keep
the original fold inside joined. This tests a combined safe decision
without baking in the incidental layout of a reduction. Use the 27
even-delivery cases reserved at b998f40 with the original weighting.
Repeat base versus joined at all four link offsets on both profiles.
Report paired ratios relative to base at each profile, losses by case,
and the range over placements. No subsequent tuning.

- Expect joined to reduce external update time at O3, with smaller
  gains at ordinary release. Split alone should explain most of that
  improvement. No prediction of a durable stream gain for equal over
  split or for lanes over the original.
- Expect dense and joined to win scheduled stride-one updates but
  not reliably improve larger steps. The stride-one cases have the
  smallest grids. Expect less than a 5% reliable whole-mix contribution
  from this guard.
- Predict a whole-stream saving above 5% for joined at explicit O3.
  Treat ordinary release as unresolved. Report any cases losing more
  than 5% even if the mean improves. These predictions apply to fixed
  placements and their controls, not a distribution of future binaries.
