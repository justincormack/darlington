# Effort

Wall times relative to start.txt, rounded to a tenth of a second.

| Milestone | Elapsed |
| --- | ---: |
| Cold proof checked with omega | 5.9 s |
| Warm proof checked with fit | 14.7 s |
| Development choices emitted | 39.7 s |
| Six local regression checks passed | 49.5 s |
| Maintainer instructions written | 67.4 s |

Both Lean runs exited zero with empty logs. Each took about 0.2 s wall time. The Python development run took about 0.02 s. Tooling used well under the CPU allowance.

I inspected the five development callers, recorded the two useful direct choices and guarded their definitions. New callers require manual analysis. Local tests validate selection and fallback only. External checking and native measurement are separate.
