# Follow-up review of the pair diagnostics and controls

On 2026-12-26 I reviewed `planes.py` (SHA-256 prefix `919bda7ad70b`), frozen `verify.py` (`ccfb68b3657b`) and the kernel versions in [audit.md](audit.md). Using the E31 Python environment with Z3 and assertions enabled, I also reran `public.py`. Both placements of R1 and R3 passed generation and checking, closing the earlier solver rerun gap.

## P2 and P4 after exposure

**Both placements of both steady groups pass under the designated header premises.** This is a reviewed diagnostic for known cases. It gives no prospective transfer result, function theorem or Lean certificate.

* I checked the nominated instruction boundaries, VEX forms, memory operands and increments. Within each key, placements 0 and 32 have identical loop bytes. P2 spans +0x60 through +0x2ec, P4 through +0x2ed. Each has 107 instructions before the count of the high plane, seven for that count and accumulation, then four scalar/control instructions.
* Relative to W(i) the two 32-byte sources for vector t start at 32t and 32t+8 for every t from 0 through 15. They cover exactly the adjacent differences starting at i through i+63, with reads confined to i…i+64. P2 loads the latter vector aligned at RDI+32t. For i = 63+d+64j and d = (−X/8) mod 4, RDI = W(i+1) is 32-aligned. P4 uses unaligned loads with RDI = W(i). Both reload the boundary from memory. There are no stores or stack accesses.
* I independently checked the 20 truth-table columns against the binary index pattern, then decoded the five reference outputs for all 1,048,576 indices u. Each equaled (u mod 16) + popcount(⌊u/16⌋), at most 31. The executable diagnostic compares all five actual outputs to that reference. The network uses only independent bitwise operations after forming the adjacent XORs. Thus the result holds at every bit position with arbitrary incoming planes. Y0…3 retain the low four digits. The fifth digit is in Y12 for P2 and Y8 for P4.
* I checked both copies of each RIP load against mask, 4+popcount and 4−popcount at 0x3000, 0x3020 and 0x3040 respectively. All are 32-aligned and the objects have no relocations. The two table halves agree. The masked 16-bit shift extracts each high nibble, and unsigned absolute differences of the lookups yield each byte's count. SAD sums eight bytes per qword, at most 64. The checked suffix adds those counts to Y4. Summing the bit identities and weighting Y4 by 16 gives the decoded prefix increment modulo 2^64, including when qword additions wrap. P2's extra RAX term is untouched.
* Both advance RDI by 512 and subtract 64 from the remaining count. P4's ESI update zero-extends correctly since 64 ≤ m−i ≤ 131071. CMP supplies CF for JAE, so continuation means m−i−64 ≥ 64. Constants and the other live state survive. P2's initial aligned path jumps into +0x69, outside the steady-header argument.

The diagnostic relies on the evaluator's maps, a trusted decoder, asserts, formatted suffix matching and manual interpretation of the scalar operations, table loads and weighted sum. It does not itself prove entry alignment, initialization, actual cleanup, tails or ABI. I checked both boundaries separately since slicing an inclusive offset interval alone does not establish them.

## R1 fault controls

I reconstructed each of the 24 objects in memory from the R1 edits and compared bytes and hashes. I ran the scalar/vector verifier at +0x60…+0x156 with the public header and rechecked each success as a certificate. I also ran the kernel image, producer and renderer and checked generated proofs with the model on Lean stdin. This second check tested expression derivation, without a serialized receipt round trip. I used the manifest labels and did not rerun native fault injection.

| Evidence | Successful controls |
|---|---|
| Conditional local step | F02 F04 F06 F07 F09 F11 F14 F18 F19 F22 F23 |
| Projected vector expression | F02 F04 F06 F10 F11 F18 F19 F20 F22 F23 |

The local verifier accepted **11/12 valid and 0/12 invalid**. F16's dword shift is valid after masking and unsupported. Failure to obtain a result need not identify the fault. For example, the TEST in F10 is unsupported. F20 fails continuation. F12 violates arbitrary incoming qword conservation even though reachable lanes stay small. F04, F07, F11, F14, F18 and F22 retain valid conditional steps despite function defects.

The expression proofs for F10 and F20 are correct within their projection, which omits the faulty scalar control. F07 and F14 lack matching preheader table bytes for the kernel, even though the local verifier may assume the correct header table. F09 uses a different equivalent blend outside the kernel's fixed immediate. These differences preclude treating the two success lists as scores for one claim.

## Lean trust check

I confirmed with `#print axioms` on `Pop32.bytes` and generated `lane4_0` proofs that the two native dependencies are real. Printing `Pop32.lowByte._native.bv_decide.ax_1_5` and its highByte counterpart shows each asserts that `Std.Tactic.BVDecide.Reflect.verifyBVExpr` on a specific expression and certificate equals true. Trust includes native execution of the certificate checker. The solver's proposed answer alone is insufficient. The separate pcCorrect, addCorrect, coverage and carry checks showed only propext, Classical.choice and Quot.sound.

## Follow-up cost

Approximate elapsed seconds by primary obligation, UTC, independent of the first review. The expression trials took 11.1 s overlapping other work. The local fault sweep took 0.27 s. These times are included below.

| Interval | Seconds | Work |
|---|---:|---|
| 17:04:29–17:04:37 | 8 | Read premises and diagnostic, rerun public cases |
| 17:04:37–17:04:57 | 20 | Review manifest, verify bytes and local results |
| 17:04:57–17:05:20 | 23 | Lean trust check, disassembly, start expression trials |
| 17:05:20–17:05:55 | 35 | Exhaustive reference, constants, control and expression comparison |
| 17:05:55–17:06:55 | 60 | Record findings, check versions and cost |

Total about 146 s including 86 s of direct review.
