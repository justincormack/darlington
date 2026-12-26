# Experiment 30 · Evaluator mapping

[Plan](../../../experiment-30-machine-code-correspondence.md) · [Recorded bindings](roles.json) · [Generator](hints.py)

These are the evaluator’s designations for the [corpus](../cases/). They precede route scoring. I read the linked code and inspected the surrounding instructions independently of checker authors. Register meanings are **premises at the nominated header**. Neither the role labels nor recovering an address proves that its contents have the expected meaning.

The hidden mapping uses a loop header, the address of the conditional jump to it and the base address of a linked permutation table. Addresses are absolute integers. The sidecar contains exactly these fields (`header`, `back`, `table`) and `roles`, mapping lowercase register names to descriptive strings. Identities in the recorded bindings are outside the sidecar. For each original and placement the sole nominated iteration runs from that header through the branch inclusive. Continuation goes back to the header and exit falls through. All observed interiors are straight-line. Multiple loops in one function are resolved in favour of the repeating block with most packed work. Smaller cleanup loops remain outside the local claim.

## State at both boundaries

* At entry, n ≤ 131072 is the original number of words. i is a multiple of k and i + k ≤ n. Initially i is zero. c is the number of odd words in the first i inputs, with precisely those words committed in order and a valid caller. Pointers are to disjoint buffers for n words. Assume valid nonwrapping buffer addresses, natural element alignment, read-only code and constants disjoint from writable space, an intact stack and the original ABI. Input offsets in role strings are in **words**. Treat register updates as unsigned machine arithmetic modulo 2⁶⁴, including a pointer computed but never dereferenced past a buffer on the exiting edge.
* `sum` is a collection of YMM registers whose horizontal sum over **all** of their qword lanes equals the committed sum modulo 2⁶⁴. No specific lane distribution is assumed. `zero` requires all 256 bits clear. `table` is the nominated base. Neither availability of a mask nor the choice of a row is assumed.
* Require the same roles after replacing i by i + k, c by c plus the new count and the sum by its new modular value. Continue exactly when i + 2k ≤ n. Otherwise fall through with n − (i + k) words remaining. Some exit registers are now dead, e.g. biased load pointers. Recover the logical position from the maintained index or pointer or by rounding n down to a multiple of k. The six rcx-indexed lookahead loops below also require r10 = i + k at exit, as that register feeds the four-word cleanup.
* Live-through ABI state, caller memory outside allowed stores and all saved slots must be preserved. MD1–3 assume r14 and rbx already saved on the stack and f261bc assumes rbx already saved. They may reuse those registers in the nominated region. RSP must stay unchanged. Re-establishing saved registers, checking the stack allocation itself, initialization and final reduction belong to the surrounding claim. No live-in flags are required. Every nominated branch consumes internally defined flags.

| Link IDs | k in words | Continuation condition on incoming i |
| --- | ---: | --- |
| packed, dword, 5579a2, 9b9a40, fc4c52 | 16 | i + 16 below n rounded down to 16 |
| AD1, AD3, b14b0b | 16, 16, 8 | remaining n − i − k ≥ k |
| AD2, 9b05d2, 4fe907, cc9a50 | 16, 16, 4, 32 | floor((n − i) / k) − 1 is nonzero |
| 9874dd | 12 | subtracting 12 from n − i − 12 has no borrow. On exit the biased value wraps until corrected |
| MD1–3 | 8 | twice floor((n − i) / 8) minus two is nonzero |
| f261bc | 8 | i/4 + 2 differs from twice floor(n / 8) |
| HD1, HD3, a39d89 | 4 | i + 8 ≤ n |
| HD2, 6ebb06, f9c282, 08ebdd, 09f6b5 | 16 | i + 32 ≤ n |
| 0c4b48, 47351a, 920188 | 32 | i + 64 ≤ n |
| 06d72e, a52017, f7bb13, d47fed, e5a6a2, 0aa52f | 16, 16, 16, 24, 24, 32 | i + 2k ≤ n using rcx, then rcx restored from r10 without changing flags |

## Production charge

The first read of the available archive was at 14:49:40 UTC on 26 December 2026. Include an estimated 12 seconds before that for agreeing the schema. Through the first complete emission at 14:50:45, production cost about 77 s. Checking the surrounding handoff instructions and all 34 back edges through 14:51:17 took another 32 s. This is **109 s total** of wall time including tool waits and communication. It covers both placements together. The initial generator emitted all 68 records in 0.300 s. Rebuilding the sidecars from the mappings during a formatting check took 0.329 s. The second placement reuses the roles but obtains the addresses afresh. The designations used one shared inspection. Independent machine-rule review and whole-call validation have separate charges.

After restoring the 68 links, run `python3 hints.py` here. It uses GNU objdump, recreates the sidecars under `.lake/e30/hints/`, and compares every digest and mapping against the recorded file. `--record` replaces the record and is only for collecting a different corpus.
