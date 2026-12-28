# 36.7 · What crossed without a solution?

[Protocol](design.md) · [Task](task.md) · [Raw reserve](../results/transfer.csv) · [Medians and dispersion](../results/transfer.tsv) · [Proof counts](../results/coverage.tsv)

Two Arm64 workers with frozen machine checks supplied the ideas. Neither was chosen for measured Arm speed. Each trial used a fresh maintainer on AMD64 with an assigned baseline and profile. The code-only condition includes ordinary source comments. The checked facts are small applicability lemmas, with a manual connection to the code. Both files pass stock Lean. The two task families have different local baselines, so compare down each column. Ratios are worse-placement medians of paired whole requests. The last column in each group is the worst ratio across all four success classes.

| Material | Rust s | Dense | Worst | Assembly s | Dense | Worst |
|---|---:|---:|---:|---:|---:|---:|
| Independent destination control for the origin strategy | — | 0.968 | 1.098 | — | 0.574 | 0.791 |
| None | 43.93 | 0.556 | 0.867 | 46.12 | 0.546 | 0.780 |
| Code | 51.61 | 0.907 | 1.030 | 35.94 | 0.544 | 0.775 |
| Explanation | 45.81 | 0.782 | 0.888 | 54.99 | 0.544 | 0.775 |
| Both | 46.42 | 0.622 | 0.967 | 40.62 | 0.543 | 0.780 |
| Both plus fact | 43.78 | 0.782 | 0.894 | 43.14 | 0.539 | 0.791 |

The [native follow-up](../native/origin.tsv) measured both Arm64 origin strategies after these sessions. Relative to their own language pilots, the split Rust source took 0.911–0.918 times the dense request time and live-flag assembly took 0.443–0.448. Both met the performance rule on the source machine. Only the assembly strategy did so in the independent destination control.

## Separate regions in Rust

The [Arm worker](R/origin.rs) loops up to m and then n. The [bound](R/Fact.lean) makes reduction modulo 8192 an identity, allowing a masking idiom that discouraged unrolling and helped Arm correspondence. On AMD64 this exact source missed the dense threshold and regressed on short inputs. The second checker could prove that code. The [explanation](R/idea.md) survived better than the exact implementation.

All five authors split the regions and adapted the schedule or index. [No material](R/0/step.rs) used four explicit common words, [code](R/1/step.rs) paired them with a masked index, [explanation](R/2/step.rs) narrowed the index, [both](R/3/step.rs) grouped four with masking, [plus fact](R/4/step.rs) removed the mask. All passed tests and would meet the performance rule on reserve. The author with both withheld nomination after a 38% short regression in training. Reserve short ratios were 0.967 and 0.958, so this is a missed candidate. Preserve the original decision. No author simply rejected the unchanged Arm strategy with controlled evidence, so there is no scored direct rejection. Neither checker discharged any of these five new mappings.

## Live arithmetic carry in assembly

The [Arm loop](M/origin.S) uses ADCS, non-flag-setting counter updates and CBNZ. The independent [AMD64 translation](../workers/D/base/x86.S) uses ADC and INC/DEC, including a flag-preserving tail test. The [explanation](M/idea.md) requires local work to keep carry intact. The [fact](M/Fact.lean) proves a one-bit outgoing quotient and the decomposition. It says nothing about flags in either ISA.

All five chose live CF, including [independent discovery](M/0/x86.S) and [explanation alone](M/2/x86.S). All nominated, passed both machine checks and confirmed on reserve. Register choices, zero-trip tests and schedules differed. Packet 4 adds no measurable separation from ordinary variation. One session per cell cannot estimate small information effects. Both problems were discoverable from the original baseline. Repeating these particular packets looks less useful than testing a case where rediscovery or recovering a missing precondition actually fails.
