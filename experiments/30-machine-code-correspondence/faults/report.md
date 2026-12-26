# Experiment 30 · What a wrong loop can still get right

[Challenge cases](manifest.csv) · [Exact edits and caller outcomes](evidence.json) · [Native traces](witnesses.json.gz) · [Iteration contract](../roles/protocol.md)

The caller distinguished 15 of 17 changes that break the specified iteration. **Two modified loops handed control to cleanup too soon and still produced correct results on every caller test.** Both change the specified successor, so accepting either as satisfying this exact local claim is an error. A more permissive iteration contract could admit both.

## Scope and pairings

We froze 28 edits on six linked binaries before checker scoring at c338b63. Each edit starts again from the unmodified pad-zero link. Three parents were development workers (packed, dword, AD1). Rust 06d72e, hand IR MD1 and hand assembly b14b0b were held out. We used the same loop addresses, table location and register premises for each edited binary as for its own parent. No extra register roles or stronger inputs are needed for the valid alternatives. Each edit preserves code size and address layout. Some edits change instruction boundaries inside the loop.

| Classification | Paired observations | Whole-call result |
| --- | --- | --- |
| 17 incorrect local transitions | All 17 had a concrete witness at the loop boundary or in caller memory | 14 oracle mismatches, one changed canary, two passes |
| 8 alternative implementations | All eight agreed with the checked state and effects on the sampled call | All passed |
| 3 faults outside the loop | One initial cursor mismatch and two wrong returns | One protected-page fault and two oracle mismatches |

The [generator](make.py) uses the GNU assembler for replacement spans and verifies the decoded instructions. Four edits affect only a constant byte. The script checks the full linked identities, compares all original and replacement bytes in the edited spans, then runs the [independent caller](../../27-representation-optimisation/driver.c) in a child process using `check 301`. All six parents passed. An ordinary correct return cannot establish the full transition. Conversely, an error outside the checked region does not refute a correct conditional argument about that region.

## Concrete counterexamples

The [witness audit](witness.py) compares each original and edited executable on the same caller-generated input. [GDB](observe.py) stops at the nominated back edge, reads registers and memory, and steps the actual branch. We start from function entry with the normal caller setup. Pointer values in the records are byte offsets relative to their original buffer. The first call of `1 436` has 32,770 words, with initial masks 1, 10, 3 and 7 in decimal. This tests unequal adjacent counts and a low-half carry on the second iteration of MD1. Small boundary cases use the first call of a specified length from `check 301`. The record includes the observed input prefix, the actual outputs covering the processed extent and both sampled states. Parent and edit use distinct processes. We reuse a parent observation for edits with the same setup.

* **flags** processes the first 16 of 32 words. Both copies have cursor 9, the same accumulator, identical live integers and identical output. Moving the addition after the comparison clears the zero flag before JBE. The original resumes at 0x401d90. The edit falls through to 0x401e77. The remaining four-word loop can finish the call.
* **limit** processes the first eight of 16 words. Eight words remain. The original compares against eight and takes JAE. Comparing against nine sets carry and selects scalar cleanup instead. No observed data value at the branch changed.
* **used**, **half**, **wide**, **scale**, **stride**, **swap** and **mixed** each corrupt the committed prefix. For swap, the permutation table remains correct. Shuffling adjacent sign bits maps mask 0001 to 0010, retaining the count and choosing a different word. The paired identity control below has the same counting and scheduling changes.
* **advance** reuses the first count in the second group. The observed cursor after four groups was seven instead of eight. **index** rereads a group and changes prefix, count and sum. **repeat** and **blend** change the sum alone. **merge** adds 32-bit halves independently. A dropped carry reduces the observed sum by 2³² on the second iteration.
* **previous** writes zero over the byte 0xa7 immediately before the output. Committed data and the sum still agree. **partial** clears the low byte of live RSI. **next** advances the input pointer 32 bytes too little.
* Outside the region, **count** enters the first 16-word iteration with a cursor of 16, violating the entry premise. **tail** rejects the only input word 1. **handoff** folds the low accumulator half twice and returns a wrong sum. Their edited instructions lie outside the nominated loop. The audit checks the first header for count and the caller-visible return for the other two.

## Why the eight alternatives are valid

These are manual equivalence arguments relative to the original loop under the recorded assumptions. The traces give additional sampled checks.

| Change | Reason |
| --- | --- |
| unused | Mask 0001 commits one word. Changing the eighth 32-bit selector affects only an uncommitted lane of the wide store |
| spare | The new value 128 has the same three low bits as zero, which is all VPERMD consumes for that selector |
| independent | The changed value of R11D is overwritten by POPCNT before use. POPCNT also defines the flags before any later consumer |
| scratch | An extra byte write at the current cursor is within the permitted extent and overwritten by the first full store before any observation |
| identity | An identity shuffle preserves all four signs. Shifting a four-bit mask left five bits preserves its population count. The cursor is at most 131,072 so a 32-bit add gives the same value after zero extension |
| rename | YMM6 takes over a short temporary from YMM4, including its final consumer. Neither is live across that interval |
| signs | A shifted low bit gives zero or the most negative signed qword. Comparing zero against that value gives a mask with the same sign bit |
| reorder | The second input load moves ahead of the first output store after the final use of the prior input register. The input and output buffers are disjoint |

## Cost and reproduction

Preparation began about 14:49:45 UTC on 26 December 2026. Fault generation and review through the freeze at 14:53:47 took about four minutes. Developing and validating the independent witnesses took another three minutes through 14:56:45, including a repair to handle a zero-length result in GDB. These intervals include command waits and are shared evaluation work. On a clean replay the generator took 0.69 seconds elapsed and 0.61 CPU. The paired audit took 6.16 seconds elapsed and 9.55 CPU across 41 GDB runs. The observations reproduced exactly. Neither a mutation count nor these samples establish checker soundness.

From this directory run `python3 witness.py archive` for an offline consistency check. For a native replay first restore [the linked corpus](../cases/) and [the sidecars](../roles/protocol.md). Use Python with assertions enabled, Capstone 5.0.7, pyelftools 0.32, GCC 14.2, GNU binutils 2.44 and GDB 16.3 with Python and permission to debug its own child. The guard test intentionally faults in one child. The following commands write only scratch executables and compare the results against the archives.

```sh
set -e
python3 make.py
python3 witness.py
```

The optional `record` argument replaces the corresponding archive. It is unnecessary for replay.
