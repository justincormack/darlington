All checks used LEAN_PATH=. lean -o Rn.olean Rn.lean. Elapsed seconds measured from start.txt, rounded to milliseconds.

- R0 passed on attempt 1 at 7.759 s. Definitional equality let run_correct handle rawRun directly.
- R1 passed on attempt 1 at 21.082 s (13.323 s since R0). Proved bit_rawAdd by using the high carry's Fin 2 bound, then rewrote step and applied ok0.
- R2 passed on attempt 5 at 52.036 s (30.954 s since R1). The first two attempts left Boolean nonzero tests under toNat unsimplified, using bne_iff_ne and a conditional lemma respectively. A third attempt failed to prove an auxiliary decide equality with simp. The fourth attempt used simp_all with a Boolean equality hypothesis, leaving tests unsimplified again. Explicitly rewriting the highest nonzero test after unfolding width worked. The function equality lets ok2 reuse ok1 directly.
