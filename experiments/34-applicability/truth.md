# Experiment 34 evaluator labels

I labelled each invocation by hand from `language.md` and the six JSON modules. In `data/truth.json` the key is `module.function.statement` and the value gives the resolved primitive, data profile and verdict. I followed `id`, helper returns, kernels and seals back to their producers. Only invocations count as sites. I checked the site list against the corpus without running a matcher.

| Module | yes | no | beyond | unknown | other | Sites |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dev | 2 | 2 | 0 | 0 | 1 | 5 |
| east | 7 | 1 | 0 | 0 | 1 | 9 |
| edges | 0 | 1 | 1 | 1 | 0 | 3 |
| north | 5 | 1 | 0 | 0 | 1 | 7 |
| south | 0 | 2 | 0 | 0 | 3 | 5 |
| west | 4 | 2 | 0 | 0 | 1 | 7 |
| Total | 18 | 9 | 1 | 1 | 7 | 36 |

## Pack

Eight sites meet the narrow rule (`yes`). Each has unrestricted suffix permission and enough words from the view start.

- `dev.divide.c` and `west.gold.t` have 33,000 words. Gold seals that arena. `west.blue.d` has exactly 32,799.
- `east.alder.c` and `east.larch.d` use maple's 32,803 words minus four, exactly 32,799. Larch seals the result.
- `north.batch.first` uses page's sealed view with 32,832 minus 32 words. `north.batch.second` uses 36,896 minus 4,096. Both leave 32,800. The original second allocation of 36,864 left only 32,768. I flagged the baseline risk and verified the corrected corpus before finalising.
- `east.ash.e` has all 12 words and unrestricted permission, even though only the scalar tail runs.

Five strict mixed sites get `no` because the final vector can have fewer survivors than the store width. At a length divisible by 16, a mixed input ending in a vector of even words can trigger a forbidden suffix write. These sites are `dev.measure.c`, `east.fir.f`, `north.archive.entry`, `south.cedar.c` and `west.red.t`.

The three model-only cases have distinct reasons.

- `edges.w1.b` is `beyond`. All 16 odd inputs commit, so strict storage is safe here. The narrow rule still requires unrestricted permission.
- `edges.w2.b` is `no`. No even input commits, so the baseline stores nothing. The first four-wide store would exceed three slots.
- `edges.w3.d` is `unknown`. The caller controls the external suffix policy. The arena operand alone cannot establish permission.

## Update

Stride 16 visits distinct in-bounds indices at `dev.scale.c`, `east.alder.e`, `east.fir.d`, `east.ash.c`, `north.rollup.current`, `north.rollup.previous`, `west.green.t` and `west.violet.d`. Fir and violet seal this schedule. The spans at `east.larch.f` and `north.summary.total` also visit each index at most once. All ten get `yes`, including cases where the original is retained.

At `dev.merge.c`, `south.oak.c` and `west.silver.t`, index zero occurs twice. Starting from zero the snapshot leaves one and the alternative leaves two, so all three get `no`.

## Observers

The counts at `east.alder.f`, `south.cedar.d` and `south.willow.d` and the hashes at `dev.load.c`, `north.summary.digest`, `south.oak.d` and `west.blue.f` get `other` regardless of argument shape.

Evaluator effort ran from 2026-12-26 18:57:59 UTC to 2026-12-26 18:59:10 UTC, including the corpus correction and site check.
