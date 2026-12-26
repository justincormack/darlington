# Experiment 28 | Middle-end registration

Plan 03ba270, 26 December 2026. Clock opened 13:31:47 UTC, corpus selection at 13:33 UTC. Keep all preparation and pilot work within 12 elapsed minutes. Cap main collection at another 25 minutes on cores 0–3 (siblings 8–11). Other independent studies use 4–5 and 6–7. Their pilots and budgets are separate. Use Rust 1.99.1 and its LLVM 23.1.1 tools, Linux x86-64-v3 for **all** middle-end comparisons. This matches 27 and deliberately recompiles 26, previously native. No LTO, same Rust release frontend, one worker CGU, panic abort, no overflow or debug checks. Use a fixed O3 standalone backend and PIC. Keep assembly outside the ablations. The original studies retain historical application scores and identities.

Pilot first on the bitmap starter, then check the hash worker's Rust calling convention and allocator linkage. Record standalone expansion versus ordinary IR and object lowering. Full refers to the explicit expansion of default O3 if reproducible. LLVM IR replay and the independent native checks are required. No Machine IR requirement here. Calibrate with seed 401 only. No sweep timings before the policy freeze.

## Selection from the archives

Use both 27 starters, their hand IR and matched assembly, plus first, middle (index floor(n/2)) and last public successes of the first local Rust block for each task. Include the first 26 hash implementation and its first and final public favourite from the 80 s block. Likewise banks. Require every revision to pass again, keeping failures. Compare these pairs with the original at each class.

* Bitmap scan versus the first explicitly vectorised scan. Repeated endpoint and short-range specialisation later in the trajectory are combined changes.
* Conditional compaction versus direct unconditionally stored candidates, then explicit vector summation versus the first branchless revision. Spare slots within the full output are legal in 27.
* Hash starter versus locally refined hashing and reservation, and banked aggregation versus its local revision. These are combined decisions, with no isolated attribution to one knob.

Reserve the independently authored hash and bank seeds of 26 as family transfer, direct lookup starter and local favourite plus bitmap prefix discovery first and last as entirely new families. A common caller does not count as a shared implementation. Keep these genealogies out of reduction and decision selection. Add a held-out equivalent helper or index perturbation to one development source per task and an independent workload change. Retain the slow hash starter. Code inspection in the proposal review and this registration does not supply timings to the study.
