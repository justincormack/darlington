# Experiment 02 — Sparse updates

[Plan](../../experiment-02-property-driven-updates.md) · [Working contract](current_value_update.yaml)

## 1. Correctness boundary

**Aim and prediction.** Test whether the remaining reads still see the original values. A repeated write should invalidate that argument even if the array has a single owner.

**Result.** On `#[0]` with indices `[0, 0]`, the snapshot returned `#[1]`, the raw current-value code returned `#[2]` and the checked selector returned `some #[1]`. [Native tests](Check.lean) passed for 330 schedules at lengths 0–32 plus explicit duplicate and UInt64 wraparound regressions. The selector rejects out-of-bounds indices before choosing an implementation, including invalid suffixes after duplicates.

[Lean checked](Sparse/Proof.lean) size preservation for both functions and equality on every distinct in-bounds schedule. At each write, distinctness excludes the written index from the remaining schedule, preserving the remaining reads. A separate lemma establishes validity for stride 16 at every array length. The proof imports the [actual kernels](Sparse/Core.lean). The fixed case uses a precomputed list for both variants. The theorem does not cover the previous range-loop implementation, the Boolean validator, generated code or storage reuse.

**Conclusion.** A producer can justify using the current-value kernel without a runtime scan. Where no such guarantee exists, check bounds and distinctness or use the snapshot on known in-bounds schedules. Test the cost of that decision next.

**Reproduce.** Run all commands in this report from `experiments/02-property-driven-updates` with the repository's pinned Lean toolchain.

```sh
lake build
.lake/build/bin/check
```
