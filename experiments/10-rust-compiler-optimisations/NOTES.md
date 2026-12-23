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
