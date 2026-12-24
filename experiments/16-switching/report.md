# Experiment 16 — Is it worth keeping a second implementation ready?

[Design](../../experiment-16-switching.md)

## 16.1 — Do the two search strategies cross over?

**Aim.** Find a real case where both choices are useful. Reuse
ripgrep from Experiment 15 with a different workload. In this
version upstream ordinarily buffers a directory search even when
a few large files dominate. An explicit --mmap enables file-backed
mapping. Both implementations are already available. This lets us
ask whether managing specialised source is even worthwhile.

On the [first upstream release](../15-conditional-evolution/data/builds/00-A-release.json)
the [exploratory pilot](data/discovery.json) gave median mapped /
default ratios of 1.406 on many small files and 0.820 on a few
large files. Binary detection can differ across read strategies.
Use explicit text mode throughout the comparison and assume immutable,
readable regular files. We ran the [pilot again](data/pilot.json)
with -a on the same training data.

| Training job | Files | MiB | R median ms | M via flag median ms | Paired M/R | M wins |
|---|---:|---:|---:|---:|---:|---:|
| Small | 1400 | 1.7 | 10.14 | 15.31 | 1.491 | 0/9 |
| Large | 6 | 60.1 | 11.63 | 10.44 | 0.898 | 9/9 |

**Decision.** Keep both choices for the experiment. The
[selector](schedule.py) combines times within each training round
using the announced fraction of large jobs. It keeps the current
choice if neither qualifies. The [schedule](data/schedule.json)
uses 10%, 95% and a borderline 80% chosen from the pilot. These
are constructed mixes. The [input identities](data/inputs.json)
fix both reserve pairs independently of the choice. The [host](data/host.txt)
is the same Ryzen machine as in 15. We reuse known releases to
measure mechanisms, with a deterministic script in place of fresh
maintainers.
