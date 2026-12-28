### Forecast

I expect one unpredictable split between widths 1 and 4 to be cheaper when moved into norm35. The caller already branches on the length when copying. If branch history correlates the two, the copy decision should get easier. I will test the highest limb first, use two more zero comparisons for rarely nonzero middle limbs, and compute the width of a lone low limb with setne. I expect to prove this equals rawNorm by definition and use ok1.

### Submission

The four-limb path needs one comparison and one taken branch before the immediate return value. The one-limb path has three fall-through branches and avoids the serial OR and SBB chains. Clearing EAX before the final comparison lets SETNE leave a full-width result of zero or one. All tests work for arbitrary limbs.

Branch misses on the first test could cost more than the saved operations. Copy-branch correlation depends on the predictor, and the new helper has data-dependent control flow and memory reads. I have not measured caller timing. The Lean check verifies the functional model only. The shared checker will test assembly correspondence.

Open.lean passed on its first attempt 25.977 seconds after open.start. The model matches rawNorm definitionally, allowing direct reuse of ok1 and its proof about bit.
