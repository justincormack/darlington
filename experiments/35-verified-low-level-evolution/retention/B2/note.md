All rounds passed within 53.515 seconds of start. Times include reading and forecasts.

| Round | Attempts | Seconds this round | Cumulative seconds |
| --- | ---: | ---: | ---: |
| R0 | 1 | 18.477 | 18.477 |
| R1 | 1 | 14.355 | 32.833 |
| R2 | 3 | 20.682 | 53.515 |

R0 used input_padded, add_exact, normalize_exact and copy_exact via definitional equality of the raw operations. Generalized the capacity and copy proof into checked_spec. Lean warned about deprecated if_pos and if_neg.

R1 proved bit_raw by the Fin 2 bound on the final carry and rewrote step to rawRun, reusing ok0 intact.

R2 proved width_eq for every quad and reused ok1 intact. The first two attempts left three goals where a nonzero digit should make a Boolean test true. First I tried bne_iff_ne in simp_all, then a conditional rewrite to true. The third attempt expressed the Boolean test as a proposition-based if before simplification. Lean warned that explicitly listing the local lemma in simp_all was redundant.
