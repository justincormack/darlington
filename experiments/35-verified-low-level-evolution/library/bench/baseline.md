## baseline

Paired with 0. Sibling 14 accumulated 0 busy ticks across 0/108 samples.

| ID | Source | poly entry mod 64 | poly bytes |
|---|---|---|---|
| 0 | `../A/base.rs` | 0, 32 | 78 |
| 1 | `../B/base.S` | 32, 0 | 72 |

| Mix | ID | ns/call +0 | ns/call +32 | Ratio +0 | Ratio +32 | Verdict |
|---|---|---|---|---|---|---|
| initial | 0 | 2.901 ± 0.005 | 2.899 ± 0.001 | 1.000 ± 0.000 | 1.000 ± 0.000 | reference |
| initial | 1 | 2.905 ± 0.004 | 2.898 ± 0.002 | 1.000 ± 0.001 | 0.999 ± 0.001 | tie |
| initial | control | 2.900 ± 0.002 | 2.898 ± 0.001 | 1.000 ± 0.001 | 1.000 ± 0.000 | tie |
| shifted | 0 | 2.649 ± 0.004 | 2.644 ± 0.002 | 1.000 ± 0.000 | 1.000 ± 0.000 | reference |
| shifted | 1 | 2.563 ± 0.002 | 2.564 ± 0.002 | 0.969 ± 0.001 | 0.970 ± 0.002 | tie |
| shifted | control | 2.647 ± 0.005 | 2.643 ± 0.002 | 0.998 ± 0.002 | 1.000 ± 0.002 | tie |
| equal | 0 | 2.776 ± 0.004 | 2.772 ± 0.003 | 1.000 ± 0.000 | 1.000 ± 0.000 | reference |
| equal | 1 | 2.734 ± 0.002 | 2.732 ± 0.002 | 0.986 ± 0.001 | 0.986 ± 0.001 | tie |
| equal | control | 2.775 ± 0.001 | 2.771 ± 0.002 | 1.000 ± 0.002 | 1.000 ± 0.001 | tie |

Diagnostic medians across both placements in ns/call. Counters are differential estimates per complete call.

| Mix | ID | vlen | vcmp | vadd | vsub | vmul | poly | vmadd | cap0 | invalid | insns | cycles |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| initial | 0 | 1.119 | 1.116 | 1.013 | 1.013 | 1.116 | 1.518 | – | 2.943 | 1.258 | 57.75 | 14.29 |
| initial | 1 | 1.018 | 1.123 | 1.013 | 1.013 | 1.115 | 1.219 | – | 2.940 | 1.258 | 55.75 | 14.30 |
| shifted | 0 | 1.158 | 1.124 | 1.014 | 1.013 | 1.123 | 1.520 | – | 2.738 | 1.258 | 54.63 | 13.02 |
| shifted | 1 | 1.018 | 1.137 | 1.013 | 1.013 | 1.116 | 1.219 | – | 2.734 | 1.258 | 52.63 | 12.65 |
