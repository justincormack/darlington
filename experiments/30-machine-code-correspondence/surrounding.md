# How far beyond the loop?

Two fixed cases and the first matched pair, each starting again from its own last local submission. Four new sessions each had 300 seconds, with the same local contract plus the [whole-function task](extension.py). All four had local coverage already. They were free to specialise to the assigned worker. There was no prior access to the evaluator's fault suite.

| Worker | Template extension, s | Data flow extension, s | Main added obligations |
| --- | ---: | ---: | --- |
| [Rust packed](../29-portable-verification/compact/fixed.py) | [258.0](data/T1-packed.json.gz) | [279.2](data/D1-packed.json.gz) | Entry split, horizontal fold, irregular control flow over the last 0–15 words |
| [Assembly AD1](../29-portable-verification/compact/assembly.py) | [177.6](data/T1-AD1.json.gz) | [276.0](data/D1-AD1.json.gz) | Remaining length, horizontal fold, scalar loop and ABI return |

The sessions used 991 author seconds in total, in addition to the local comparison. The cumulative author charge if both extensions were required is about 1,521 s for T1 and 1,657 s for D1 including their earlier construction and repairs. The local work served many workers. The extension cost is concentrated on two. These charges exclude the coordinator's replay and inspection and are separate from the staged local reviews.

## What was checked

* AD1 copies the output pointer before reusing RDX. Short calls skip the vector loop with zero count and sum. At the join, RDI advances by 16 words per iteration, RSI has the remaining length and YMM0 holds four partial sums. Extracting the upper half, adding, shifting eight bytes and adding again leaves the horizontal sum in the low qword. The residual loop appends only if the low byte is odd, advances one word and decrements RSI until zero. T1 checks an exact sequence with typed operands and edge targets over 78 instructions. D1 interprets the entry and reduction and checks both paths of one tail iteration against the invariant.
* Rust packed rounds n down to F, a multiple of 16. The zero-block path supplies zero count and sum. The nonempty path joins it with R8 equal to F and RCX equal to the horizontal sum. R9 represents F − n modulo 2⁶⁴. The first scalar loop consumes (n − F) modulo four words. Comparing the original negative remainder with −4 as unsigned after excluding zero determines whether four-word groups remain. Each group has a path skipping each rejected store. T1 checks 128 instructions with explicit control-flow templates. D1 splits on short versus long and each residue modulo 16, then checks the 32 cases including address bounds, branch outcomes and odd/even alternatives.
* All four require stable output, RAX count, RDX modular sum, unchanged nonvolatile registers and a regular near return. The whole-function rules assume the specified target, normal linked image, valid disjoint buffers and intact call frame.

The [replay](surrounding.py) obtained whole-function acceptance for all four submissions at both placements with and without hints. On the relevant [controls](faults/report.md), all refused the faulty entry, reduction or tail when applied to the corresponding worker. None accepted a paired internal fault. Both Rust extensions accepted the unused-lane edit. Only D1 accepted the assembly register rename and neither accepted the valid shuffle variant. The extra coverage is specialised and can be brittle. The array of cases is too small for a method ranking.

[Full receipts](data/surrounding.json.gz) include guards, operand traces, join conditions and return evidence. Run `python3 inspect_run.py D1 packed` or the equivalent for T1 and AD1 for source. Coordinator review compared the decoded entry, reduction and cleanup against the reports and reran the controls. This was a bounded inspection, without a separate timed rule reviewer per extension. The evidence is conditional on the authored instruction rules. We have no formal proof of those rules or of compiler behaviour.
