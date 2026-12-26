# Experiment 26 | Pilot registration

Host clock 2026-12-26 11:50:24 UTC after plan commit 18605b2. Bound initial
task and harness work to 15 minutes, generator and screening setup to another
10, two independent alternative seed packets at 180 s each. Cap the pilot
including native work at 30 minutes. Allow 40 minutes after freeze for scored
collection, four one-core jobs at a time, plus analysis. Record elapsed
authoring windows separately from machine costs and inference. Core pool
0–3 on Ryzen 7 255, siblings 8–11 monitored. Experiment 27 uses 4–7.
Use Rust 1.99.1, x86-64 host CPU, opt-level only varied, one codegen unit,
panic abort, overflow checks and debug assertions off, no LTO or incremental.
Only safe standard Rust in candidates. Measure the entire request against
an independently implemented oracle. Provisional 5% margin. Pilot seed 17.
Require a family spread over 5% and a local improvement over 5% on at
least one class confirmed on seed 19. Otherwise retain the negative control.
No gate on a successful hybrid or estimator. Classify without rankings.
All times include index creation, each batch and returning owned results.
Resource cap 64 MiB live heap growth from request start, including output.
