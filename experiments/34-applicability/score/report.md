# Independent native scoring

The ten [frozen targets](targets.json) confirmed individually on both links. Together they saved **11.63 / 12.31 ms** per ordered mix on links 1 / 2, or **31.1% / 32.2%**. Applying all 16 legal changes tied this selection. M missed one confirmed gain but tied it too. P, G and D30 needed 21.8–23.5% more time than the selected mix. These comparisons cover the eight distinct measured portfolios only.

## Linked confirmation

The [32 labels](freeze.json) select eight distinct sets of bits. K, the pilot heuristic, all E and A checkpoints, and all nomination checkpoints except function30 select the screen set. Function30 selects unchanged. D120 selects D60. Equal choices share observations. [Full results](summary.csv) include every label, class and reference. The unmodified reference took 38.00 / 38.64 ms at the median. The unchanged row is a separate execution of exactly that code to measure noise. It earns zero savings.

| Choice | Changes | Warm / base | Paired ms saved | Warm / screen | Fresh / base |
|---|---:|---:|---:|---:|---:|
| unchanged | 0 | 1.002 / 0.997 | −0.09 / 0.11 | 1.451 / 1.470 | 1.007 / 1.006 |
| all | 16 | 0.689 / 0.674 | 11.91 / 12.56 | 1.001 / 0.996 | 0.689 / 0.716 |
| screen | 10 | 0.689 / 0.678 | 11.63 / 12.31 | 1 / 1 | 0.622 / 0.717 |
| M | 9 | 0.696 / 0.688 | 11.48 / 12.00 | 1.008 / 1.007 | 0.705 / 0.700 |
| P | 6 | 0.848 / 0.834 | 5.82 / 6.38 | 1.227 / 1.225 | 0.820 / 0.839 |
| G | 5 | 0.846 / 0.837 | 5.76 / 6.31 | 1.227 / 1.235 | 0.831 / 0.862 |
| D30 | 7 | 0.842 / 0.836 | 6.01 / 6.30 | 1.218 / 1.228 | 0.862 / 0.852 |
| D60 | 12 | 0.687 / 0.682 | 11.85 / 12.19 | 1.001 / 1.004 | 0.715 / 0.706 |

Each warm cell is a median of nine within-block ratios or time differences. Differences and ratios use the same paired observations and are summarised independently. The smallest ratios against baseline were D60 on link 1 and all on link 2. Both tied screen in direct comparisons. No unique best was established. The last column uses one fresh process per arm and link and is diagnostic only.

**No class regressed** against baseline by the [registered](../registration.md) criterion. Class time sums actual intervals inside each whole run for sites of one primitive and profile. A0 and A2 improved for every changed portfolio except D30's unchanged A2. B0 improved for all, screen, D30 and D60, was unresolved for M and P, and tied for G. B1 and B2 always tied. A1 was unresolved for all and screen, including a 0.946 ratio on link 2 for screen despite unchanged A1 code. All other A1 comparisons tied.

## Independent site evidence

[Site results](sites.csv) give both links, controls, fresh observations and a sensitivity calculation. The [screen](screen.csv) used independent placement seeds 87131 and 278441. [Confirmation](individual.csv) used 192307 and 937121. Both found gains on all six A0/A2 sites and all four B0 sites. Confirmation ratios were 0.296–0.352 for large pack and 0.929–0.942 for sparse unique updates. The five B1/B2 sites tied. Both runs also timed scalar-only east.ash.e faster, but its 12 words never reach a full-width store. The identical control for this site in the screen was unresolved at 1.058 / 1.000. The scalar site was excluded from target selection by design. All other identical site controls tied, including all 16 on confirmation.

For each comparison require both warm medians below 0.95 for a win, both above 1.05 for a loss, both within the inclusive band for a tie, otherwise report unresolved. These are repeatability checks across placements and seeds. They do not give confidence intervals. CPU 6 on an AMD Ryzen 7 255 ran all samples. Active ticks on sibling 14 occurred in 3 of 704 screen pairs, 42 of 704 confirmation pairs and 0 of 198 whole runs, including warmups and fresh observations. All were retained. Omitting pairs with observed ticks leaves the classification of every changed site intact. This check cannot exclude activity below tick resolution.

## Execution, scope and cost

[Driver](driver.c) links one [pack](../compact/report.md) and one [update](../sparse/report.md) library per process. Link 1 uses the ordinary objects and link 2 the padded placements. A monotonic raw clock encloses the ordered calls, including dispatch, caller work and site boundary clocks. Input descriptors and worker bits arrive before timing. Initialisation of the Lean runtime, loading, process creation and IPC are excluded even in fresh runs. Pack repeats the worker on hot buffers prepared once per batch. Sparse includes preparation per repetition and one schedule per batch. See the [caller model](../language.md) for representation limits.

[Whole runs](whole.csv) shuffled all arms within each block, including the unchanged duplicate. The seeds 393241 and 1578211 generate separate streams for the two placements. Each arm sees identical per-site inputs in a block. Every mix runs all 16 legal calls in east, west, north order, one batch per site using the [frozen order](freeze.json) and repetitions A0/1/2 = 180/480000/210 and B0/1/2 = 5/5/3. One warmup block precedes the nine scored blocks and fresh diagnostic. Individual comparisons separately shuffle sites and pair order. Per-site digests agreed across every arm and pair. Digest checks supplement the worker tests and evidence checks. They cannot establish full output equality or legality.

The same executables contain both choices. GNU size reports 18,676 / 18,772 bytes of combined driver and worker library .text excluding common dynamic dependencies. Fresh peak process RSS ranged from 27,096 to 31,492 KiB with 31,184 / 31,192 KiB for base. This includes runtime overhead and gives one observation per arm and placement. Warm RSS is cumulative across choices. No per-site allocation inference follows.

[Screen](screen.json), [individual](individual.json) and [whole](whole.json) logs retain UTC, hashes and costs. Wall / CPU seconds were 4.607 / 4.597, 4.730 / 4.724 and 6.344 / 6.342 respectively. Individual and screen include driver compilation. Whole reuses the verified identical links. Evaluator work was separate from delivery, approximately 18:58–19:00 and 19:09–19:11 UTC on 26 December 2026. No agent token accounting was available here.

## Reproduction

Rebuild both library pairs as described in their reports. From this directory on the same Linux CPU topology with Python 3.11+, GCC and GNU size, run the following commands. The first three replace recorded observations and targets. To regenerate only the summaries use the last command alone. Confirmation requires the frozen screen choices in the [submitted plans](../data/plans.json) and exactly the screen build identities. A different screen result constitutes a new experiment.

```sh
python3 evaluate.py screen
python3 targets.py
python3 confirm.py
python3 summarize.py
```
