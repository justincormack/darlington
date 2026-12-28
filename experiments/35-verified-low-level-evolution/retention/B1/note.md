# B1

All three theorems compiled in 76.660 seconds elapsed. Durations below include forecasts and reading time since the previous round.

| Round | Checks | Round seconds | Cumulative seconds |
| --- | ---: | ---: | ---: |
| R0 | 3 | 41.776 | 41.776 |
| R1 | 1 | 14.269 | 56.045 |
| R2 | 3 | 20.615 | 76.660 |

- R0 began with two checks of auxiliary theorems. The first failed when omega treated radix symbolically and split_ifs was unavailable. Simplifying radix and repeating split made the second pass. The full theorem passed on first check with an if_neg deprecation warning.
- R1 reused ok0 unchanged. The edit touched carry encoding. The carry bound from the final adc gave pointwise equality of bit applied to rawAdd with rawAdd.
- R2 reused ok1 unchanged after proving width = rawNorm. The initial simp proof left Boolean inequalities under toNat. Adding bne_iff_ne to simp also failed. Supplying explicit equalities with bne_iff_ne.mpr worked.
