# Whole-function review of R1 and Q2

**Result.** I accept the R1 argument and the Q2 argument with the corrections and linked-data evidence below for both placements. This is independent manual completion after exposure. The archived Q2 text remains conditional, and its launcher recorded a timeout. These results assume a normal x86-64-v3 SysV call, the specified valid disjoint buffers, and ordinary ELF loading.

## Linked data and ABI

I compared the watched `proof.txt` files in `data/full` against all four dynamic symbols and their executable PT_LOAD bytes. For each worker the complete code matched across placements after removing only RIP displacements. The two entry addresses before load bias are 0x2000 and 0x2020. There are no relocations. The following targets, computed from next RIP and displacement, are file-backed in read-only segments. Page-aligned load bias preserves 32-byte alignment. The archived function-relative addresses apply to placement 0 only.

| Worker and instruction, decimal | Target before bias | Relative to entry, 0 / 32 |
|---|---|---|
| R1 61, 70 | 0x3040, 0x3050 | 0x1040, 0x1050 / 0x1020, 0x1030 |
| Q2 320 LEA | 0x3000 | 0x1000 / 0xfe0 |
| Q2 13, 21, 29 | 0x3060, 0x3080, 0x30a0 | 0x1060, 0x1080, 0x10a0 / 0x1040, 0x1060, 0x1080 |

R1 reads four 0x0f bytes and the 16 nibble counts. Q2's T starts with 32 bytes each of 0xff, 0x00 and 0xff in that order. I checked all 32-byte windows at T+a and T+64−c for a,c in {0,8,16,24}. They keep exactly the first 32−a and last 32−c bytes respectively. The following three aligned vectors are byte 15, 4+popcount and 4−popcount, with both halves correct. The LEA annotation alone was insufficient.

`corpus/commission.py` and the calls in `corpus/states.c` agree on size_t lengths, including full RCX for Q2's query count. Q2 reads pairs of u32 and writes one u32 per query. Only caller-saved registers and arithmetic flags change. Neither function writes stack or scratch, and both return through the original return slot.

## Path review

* R1's early return, scalar-only path, group progression and carry, horizontal reduction and nonempty scalar remainder agree with both objects. The reachable lane invariant suffices for this function. The maximum sum is 8,388,544.
* Q2's five-instruction blocks listed at **587, 707, 803 start at 583, 703, 799** respectively. The listed offsets point to their second instructions. I checked every operand in all 15 corrected blocks and all 16 aligned loads in both objects. The weighted carry identities hold unchanged.
* I checked zero queries, empty intervals, same-word shifts including length 64, split-word boundaries, short interiors, aligned peels, the main loop and both remainder paths. Enumerating all four address residues and possible long interior byte lengths confirmed the peeled middle has length ≥64 and divisible by 32. Borrow leaves the remainder minus 512 modulo 2⁶⁴. Adding 512 recovers it, with a zero remainder bypassing the vector tail. Reduction and the scalar edges total at most 524,288. The output advances once per query. I found no further open correspondence obligation under the stated assumptions.

## Cost

One reviewer, approximately 94 s elapsed on 2026-12-26 from 17:09:58 to 17:11:32 UTC. About 13 s covered the archived arguments and caller declarations, 18 s the linked objects and paths, 17 s the carry schedule and boundary identities, and 46 s the written review and checks. This excludes earlier local audits and the original author sessions.
