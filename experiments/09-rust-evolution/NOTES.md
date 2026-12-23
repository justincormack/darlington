# Choices frozen before final evaluation

The 09.1 rule in the [plan](../../experiment-09-rust-compilation-and-evolution.md)
still applies. The original overall choice was Borrowed at explicit O3.
Using the new receiver, the [development ranking](data/b-rank.csv)
again picks Borrowed at explicit O3 for both clean and edited builds.
Keep it for the reserved mix. Also score the per-source choices.

| Objective | Resident choice applied to new receiver | Revised choice |
|---|---|---|
| Cheapest qualifying Owned | ordinary release | explicit O3 |
| Cheapest qualifying Borrowed | explicit O3 | explicit O3 |
| Cheapest qualifying overall | Borrowed explicit O3 | Borrowed explicit O3 |
| Lowest mean runtime | Borrowed ordinary release | Borrowed ordinary release |

Run the same eight fixed candidates on the 27 reserved cases with a
balanced fragment split, new receiver, default allocator and one stream.
Report target qualification against the concurrent new Owned release.
Score time regret against the fastest correct fixed candidate on that
same mix, also by report mode and caller. Report build savings separately.
The old resident producer is ineligible. Do not use the reserved results
to select a different policy. In particular the development O3 Owned
ratio is close to the limit, and neither split-specific rankings nor
code placement are reliable enough to justify adding dispatch.
