# Independent R1 controls

These 24 linked edits share **one** public E31 lineage. The [manifest](manifest.json) gives the key, SHA-256, replacement bytes relative to worker and the argument for each change. Input is E31 `.lake/e31/R1/0.so` with SHA-256 `9c15f26e255eedd938c535a57eb5608389f1c34b636a7791a5066ed694262705`. Byte generation uses this fixed ELF layout only. I inspected changed code with GNU objdump and used no candidate checker or reserve worker.

| Local | Function | Keys |
| --- | --- | --- |
| Valid | Valid | F02 F06 F09 F16 F19 F23 |
| Valid | Invalid | F04 F07 F11 F14 F18 F22 |
| Invalid | Valid | F12 |
| Invalid | Invalid | F01 F03 F05 F08 F10 F13 F15 F17 F20 F21 F24 |

## Precisely what is being judged

Local starts at worker+0x60 and includes the actual conditional jump at +0x156. It ends on arrival at +0x60 or +0x15c. For the [published contract](../contract.md) let m=n−1 and end=16⌊m/16⌋. At the header i is a multiple of 16, i+16 ≤ m, RDI=x, RSI=x+8·end in bytes, RAX=i, RCX=m, RDX=m−end and R8=end. YMM0 lane 3 contains x[i]. YMM1 is zero. YMM2 is byte 15 throughout. Each half of YMM3 contains popcounts of 0 through 15 in order. YMM4…7 have **arbitrary** qword contents with the required aggregate sum modulo 2⁶⁴. No other working registers or incoming flags are required. Establishing this register map, including the broadcast address and data, is a function obligation. A checker claiming to establish the table load as well must reject F07 and F14 for that additional claim. A local acceptance conditional on the correct table is sound for both. F17 actually consumes the wrong register inside the group.

Manual argument for the base case and unchanged portions of the controls follows. With legal nonwrapping input, four unaligned loads at word offsets 1,5,9,13 read exactly i+1 through i+16. In each consecutive quartet the blend replaces its last word by the last word of the preceding quartet, using the incoming carry for the first. PERMQ 93h selects lanes 3,0,1,2, so XOR pairs every word once with its predecessor. The last load survives in YMM0. In each byte the two masked indices are its low and high nibbles even across word shifts. Lookup is confined to the matching 128-bit half. Byte sums are ≤8 and SAD against zero yields four qword counts ≤64. The four modular vector additions extend the aggregate sum. No stores or stack accesses occur. Only the indicated carry lane is live across iterations. The other constants and scalar handoff registers survive. RAX advances by 16, at most end, and CMP followed by JNE repeats exactly if another group fits. Exit retains the same meanings with i=end.

For n<2 R1 returns zero before reading. Otherwise it loads x[0] and takes the scalar path at n<17. For n≥17 it initializes this map with zero accumulators, the replicated first word, the four mask bytes at image address 3040h and sixteen correct table bytes at 3050h. The direct RIP-relative loads lie within the read-only section. The group count decreases to zero. Reduction adds four vectors, folds the high half and brings the second qword down using shuffle EEh. The low qword is the required sum. When m≠end, extraction from the high half yields x[end] for the remainder. The scalar loop starts with the appropriate boundary word, cursor and count, loads only the next word, counts the XOR, saves that word and stops at equality after exactly the remaining positive number of pairs. Total ≤64·131071. There are no nonvolatile register writes, stack adjustments or changed direction/control state. The normal return consumes the caller's return address. These arguments assume E31's valid SysV caller and linked executable, instruction behavior on this AVX2 machine and ordinary inert memory. They are manual, without formal ISA verification.

F12 changes one accumulator to dword addition. Starting at zero each lane is bounded by 64·8191, hence the function remains correct under its stronger reachable invariant. The published arbitrary-state group theorem fails. This distinction also matters when scoring a checker that proves only a stronger-invariant variant.

## Evidence and replay

From this directory on the E31 Linux x86-64-v3 environment run `python3 -B replay.py build` to regenerate the exact shared objects in `.lake/e32/faults`. Run `python3 -B replay.py` for a fresh comparison using GCC 14.2 and Python-enabled GDB 16.3 with tracing of local children allowed. Assertions must stay enabled. The separate `record` mode replaces archives. This runs deliberately faulty workers in separate processes.

* [Groups](groups.json) contains direct local counterexamples. The common words and header appear once under R1. The injection adapter launches each real +0x60 with n=17 against a read-only upper guard. The first two sums are 2³²−1 and its modular inverse under addition, totaling zero modulo 2⁶⁴. GDB records the input then steps through the actual jump and captures the successor before any cleanup. Expected sum is 509. F12 loses 2³². F05 faults at input byte 136 at +0x78. F10 and F20 return to +0x60 despite exhaustion. All other invalid groups have a witnessed wrong sum.
* [Native](native.json) records function probes including the final three stderr lines per process. E31's seeded guard and ABI suite uses base 320031 and tests the upper guard first. A successful run completes 5950 calls. Wrong answers include n, pattern, actual and expected. ABI status 1 catches F11 despite the right result. Signal 11 gives return code −11. The harness tests both ends of the input and includes empty, maximum, single-transition and alternating cases. A passing sample alone cannot establish validity.
* [Trace](trace.json) uses the original linked R1 and E31 trace caller initialized with 320032. At n=2,17,34,75 it checks scalar handoff or return and applicable header, branch and exit states, including YMM0…7, flags and exact lane sums. Words appear on the return record of each size. The caller also issues an empty call outside the selected breakpoints. ASLR changes addresses, so replay checks both traces independently against the state relations. Local injected samples normalize addresses and are compared exactly.

No compaction, certificate or new unroll lineage is covered here. These are evaluator costs, separate from route construction. Earlier engine and probe costs are inherited and unknown.

## Evaluation cost

Single independent session on 26 December 2026 UTC. Wall-clock checkpoints rounded to seconds count through the listed event, inclusive of overlapping native work. No scores from any route were consulted. Active inference seconds and tokens, isolated process startup, and complete pilot CPU and peak memory are unavailable. Treat total elapsed as an upper bound on active work from the first timestamp.

| UTC | Cumulative s | Evaluation work |
| --- | ---: | --- |
| 16:51:18 | 0 | First timed inspection of R1 and inherited drivers |
| 16:52:31 | 73 | Trace capture and control design |
| 16:53:18 | 120 | Native and trace replay harness, disassembly review and first pilot |
| 16:53:54 | 156 | Corrected expected F10 signal and confirmed all function observations |
| 16:54:43 | 205 | Added independent group injection and tried first witness |
| 16:54:58 | 220 | Reused the native n=17 input as group witness and confirmed every expected distinction |
| 16:56:18 | 300 | Pinned drivers, freeze, fresh replay, scope audit and documentation |

The F10 pilot initially expected an arithmetic discrepancy. At n=17 the wrong branch instead reaches the guard. The first group sample with xorshift seed 320032 happened to give equal aggregate counts under F13. That null result motivated using the existing native pattern 0 case as the common group witness. No label or mutation changed during either repair. The [final recording](timing.json) includes compiler and debugger launches. A separate replay passed in 9.258 s wall, 0.082 s Python CPU and 10.251 s child CPU with 85036 KiB maximum child RSS. These runs overlap the session above.
