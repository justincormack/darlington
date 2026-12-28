# Source predictions · 11:58 UTC, before running controls

Mutate the frozen pilot source in isolated directories, recompile, regenerate
MIR and Lean, and rerun the unchanged proof with the new identities. For the
base branch predict that dropping the final propagated carry breaks base_add
(all limbs set plus one), shifting the first store breaks base_refines
(1 + 0), and skipping normalization by always returning 4 breaks base_len
(empty addition). Some optimizations might remove a helper or introduce a
different MIR operator. A parser rejection alone does not count as detecting
the wrong semantics. Predict an identical rebuild passes.
