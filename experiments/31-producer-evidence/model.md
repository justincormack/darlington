# Prefix arithmetic for Experiment 31

[Model.lean](Model.lean) supplies one mathematical interpretation of the checker's prefix symbol `S(i)`. It uses the [bitmap model](../29-portable-verification/proofs/models/Bitmap.lean) and its [earlier dependency](../27-representation-optimisation/Models27.lean). Run `./model.sh` here with the repository's Lean toolchain. The script compiles the dependencies in sequence, writing their object files to `.lake/e31/model` at the repository root.

| Claim | Lean result |
| --- | --- |
| Start with zero. Adding the next population count gives the next prefix. | `start`, `step` |
| An arbitrary list of partial sums totalling the old prefix plus the next block of counts gives the new prefix. | `block` |
| A word contributes 0 through 64. Any k steps add 0 through 64k, and the prefix after i steps lies between 0 and 64i. | `contribution`, `span`, `bounds` |
| For adjacent differences, use `S(i) = total (pairs xs) i`. The contribution at i is exactly the number of true bits after XOR of words i and i + 1. The final result covers all adjacent pairs, including zero pairs for lengths 0 and 1. Every legal prefix fits in u64. | `pairCount`, `pairStep`, `pairTotal`, `pairFits` |
| For the bitmap index, use `S(i) = total xs i`. Each slot from 0 through n exists, counts all true bits before word i and fits in u32. | `bitmapSlot`, reusing `Bitmap29.construction`, `entry`, `full_words` and `fits` |

A word here maps each of 64 bit positions to a Boolean. All sums use mathematical integers. The proofs justify prefix arithmetic conditional on the implementation identifying the inputs, computing these bit operations and taking the required steps. In particular, the bound on the total alone does not bound arbitrary signed partial sums. The machine checker must account for register widths, arithmetic, coverage of all contributions, and actual stores. The connection from its rules to the Lean statements is manual. Lean does not check the decoder, instruction semantics, solver or executable.

The first successful full replay took 1.18 s wall on Lean 4.37.1. All eleven local declarations report only subsets of `propext`, `Classical.choice` and `Quot.sound`. Development included one library probe and three failed elaborations before the successful replay.
