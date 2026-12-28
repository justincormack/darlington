# Independent review of the linked pilots

**The four retained `step` bodies support the worker claim** under the [contract](contract.md) and the trust assumptions below. The fixed control also reproduced. This review covers the linked symbols and the argument connecting them to the arithmetic models. The public variable-length adapters still require separate machine evidence. Arm64 executions used QEMU.

## Checker scope and a false acceptance

The original [loop checker](pilot/loop.py) (SHA-256 `a5caf7010a1dde2b78384d838f172951c9dc47c5a0cfd3df3b039512b05855c8`) accepted an out-of-scope memory operand. In a copy in memory of `x86-d`, replace the bytes at step + 0x16 from `480fbae0004e1314ce` to `0fbae000644e1314ce`. The shorter BT tests the same bit. The extra byte prefixes ADC with FS. A nonzero FS base changes the load address, yet all four paths passed with the original map. The altered ELF hash was `55d35d3fe49293caf534f74f90e9df112651942b74ecbea6dbd20e53a1776d4c`. I did not execute the mutation.

The revised checker (`be31c9abf171c1c8d64e8182407e085c79523abf64e9bad06f5e3df64f9be361`) rejects the [same mutation](pilot/segment_control.py) at the prefixed ADC. I repeated the regression, the four positive checks and eight assembly fault checks after the fix. The positive path evidence was unchanged. No reviewed body uses such an override.

**A mnemonic allowlist alone is insufficient for admitting new code.** Check operand classes, segment and address-size overrides, implicit state, defined flags, access widths, and call/return forms on every new link. This also applies to the inherited fixed AMD64 checker. The pilot admits only bounded segments in practice (eight representative words per region, fewer than ten binary decisions and a 100-iteration interpreter limit). Unsupported shapes and timeouts leave proof obligations open.

## Worker replay

I reran the checks on the existing linked executables and compared hashes, symbol bytes, maps, branch strings, offsets, destinations and store counts against the four evidence files. GNU disassembly matched [linked.txt](pilot/linked.txt). The symbols lie in read/execute mappings with no overlapping relocations observed. The only decoded instruction absent from the paths is the unreachable alignment NOP at AMD64 Rust +0x0c.

| Worker | Bytes | Cut offset | Index, carry | Segments |
|---|---:|---:|---|---:|
| [AMD64 Rust](pilot/x86-r.evidence) | 61 | 47 | R9, RAX | 6 |
| [AMD64 assembly](pilot/x86-d.evidence) | 44 | 5 | R9, RAX | 4 |
| [Arm64 Rust](pilot/arm-r.evidence) | 88 | 60 | X9, X8 | 6 |
| [Arm64 assembly](pilot/arm-d.evidence) | 68 | 8 | X5, X6 | 4 |

Each Rust entry either returns zero on empty input or establishes the cut with i < n. The two choices of shorter-operand access each split into return and back edge. Assembly enters the cut even for n = 0, then exits or performs one of two updates. The path tree exhausts both outcomes at each conditional. Every back edge writes one word, increments i, and decreases n − i. Exit requires exactly n words. The check uses m ≤ n ≤ 4097, covering the registered worker range and the extra scratch limb. There is no unrolling assumption about the total length.

The five ABI arguments survive each back edge. AMD64 BT supplies CF to ADC, SETB records the bit, and the upper return bits stay zero. Arm64 CMP against one supplies C to ADCS and CSET records the bit. Intervening instructions preserve the live flags. Only direct branches and plain returns occur. AMD64 uses its original return slot and pops eight bytes. Arm64 returns through X30. No worker allocates a frame, modifies preserved registers, touches vector state, changes DF or uses X18. Assume normal ABI entry, valid return state, and mapped ordinary memory, including a return slot separate from data.

### Manual connection to Lean

Take the heap after i stores and the mapped carry at that boundary, starting with the entry heap and zero. The concrete addresses inside Triton select independent symbolic words. The path queries also require the effective addresses to equal the symbolic bases plus 8i, with i < n and i < m for a B read. The actual forms read A and the optional B before the sole store to D. Substituting equal values for shared read-only inputs preserves universal equalities. When D = A, instantiate the current A word from that heap and require B separate from D. No path reads the overwritten prefix. No instruction has a second data write.

With the incoming bit at most one, the largest total is 2⁶⁵ − 1. The low 64 bits and bit 64 therefore give the exact remainder and quotient by 2⁶⁴. The checked address, store value, carry and absence of other stores supply [Model.lean](proof/Model.lean)'s `Store` premise. Aligned, nonwrapping regions justify whole-word projection and `no_wrap`. Then `address_trace` gives the entry-operand sum and frame, and `Result.parts` and `Result.eq_worker` identify the returned parts and fold operation. Progress and the finite branch trees give termination separately. This instantiation is a reviewed mathematical argument. Lean does not import the ELF or solver queries.

I replayed both Lean files with warnings treated as errors. The printed dependencies were standard Lean axioms. The principal model covers trimming, width sufficiency, validation priority and delayed commitment, including the binary alias case. Abstract patch counts cannot establish a physical implementation's read order or rule out transient stores. Trust includes ELF loading, Capstone and Triton decoding, Triton's instruction and memory semantics, solver answers, Python path construction, the ABI interpretation and the Lean kernel.

## Controls and limits

* [Smoke tests](pilot/smoke.c) passed 1,740 cases per link plus the empty null-pointer call. The long-length samples stride m by 127. They do not exhaust the boundary pairs.
* All eight original [assembly mutations](pilot/faults.py) reproduced. Each saved-register edit also removes index initialization, so that rejection alone cannot isolate preservation. The original driver accepts broad exceptions. I separately changed each Rust body in memory, one edit at a time. Dropping carry, reversing the empty branch and changing the increment to zero each gave a SAT counterexample. Redirecting the store to A failed the region assertion on both targets.
* The [fixed control](fixed/report.md) reproduced 36 entry verdicts and 94 terminal paths including both addition layouts, all 10,000 requests per build and the decoder comparison. Checking the existing 24 relinked mutations reproduced 20 refusals and four harmless scratch reassignments. Its value-preserving saved-register edits isolate preservation. The fixed results concern arithmetic modulo 2¹²⁸.
* For the fixed products, arbitrary replacement halves overapproximate the real products once operand matches are established. Instantiating them with actual halves in Horner order recovers the low-low and cross terms. AMD64 two-operand IMUL keeps the same low half for signed and unsigned inputs. Its undefined flags are dead here. The Arm64 checker also compares each product instruction result before replacement. The adapter proof permits arbitrary returned pairs and uses the verified `poly` at the resolved target. Both adapters require 32 bytes including the internal AMD64 return slot. The AMD64 vector store uses MOVUPS, and MOVDQA is register-only. The Arm64 scalar pairs leave preserved vector state alone.

## Review cost

One reviewer, approximately 13:06:15–13:10:00 UTC on 28 December 2026, about 225 agent-seconds including review and reporting. Used the repository's `.lake/e35env/bin/python` with bytecode writes disabled. I checked existing links and fault artifacts, leaving the authors' build and replay records untouched. Timed runs in wall/user/system seconds were 0.94/0.87/0.06 for the pilot replay, 0.56/0.87/0.14 for the model script, 5.62/5.25/0.39 for fixed replay, 0.58/0.92/0.11 for the fixed Lean model, 0.41/0.37/0.03 for extra Rust faults and fixed operand inspection and 0.80/0.73/0.07 for the post-fix checks. These costs are included in review time.
