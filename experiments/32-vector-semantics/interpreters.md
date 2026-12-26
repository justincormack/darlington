# Static review of R interpreters

Routes identify authors in `data/jobs/R{1,2,3}-{stage}.json.gz`. I checked `watched` sources and answers, execution records, [task](task.md) and [physical maps](corpus/premises.md).

| Stage and case | Route 1 | Route 2 | Route 3 |
|---|---|---|---|
| public R1, R3 | Both groups | Both groups | Both groups |
| first P1 | Expression | Expression | No answer |
| first P2 | Restricted group | Restricted group | No answer |
| third P3 | Expression | Group with phase qualification | Expression with false counter |
| fourth P4 | Group | Group | Group |
| last P5 | Group | Group | Group |
| scan Q1, Q2 | Both groups | Both groups | Both groups |

“Group” here means the interpreter supports the stated conditional step when combined with the author's scalar reasoning. This review gives no independent certificate acceptance or function credit.

## What each route derives

1. **Route 1.** Public `Machine.step` tracks nibbles through blends and permutations. `summarize` removes the lane's old term and checks all 16 positions per pair. On P and Q, `Network.reduce` reverses graph matches for full adders, checking carry weights and the high terms obtained from the actual nibble reduction. It inserts evidence into a separately written answer.
2. **Route 2.** Public `Machine` checks shuffle halves, nibble multiplicities, carry and old terms. On P and Q, `check` substitutes gates backwards, requiring product coefficients to cancel. Repeating one symbolic qword works because the gates preserve lanes. The generated origin lists alone cannot verify cancellation. The first job timed out after saving both answers.
3. **Route 3.** Public `Machine` records byte routing and formal sums. `Planes.logic` propagates popcount expressions forward with shared intersections. Like route 2, it checks disjointness before adding OR inputs. `Counts` matches low/high tags after cancelling table biases. `ScanPlanes` reuses this with word leaves. The first job printed evidence but timed out without an answer.

## Premises and exceptions

- **Public, P4 and P5.** All three account for the public boundary and outgoing high lane, including the R3 transpose and VEX zeroing. The P4 proofs use the zero-extending ESI update and unsigned comparison. P5 preserves both rounded limits and RDX. The biased lookup tables and weighted plane decoding must be read from the prose, since the short schema alone cannot specify them.
- **P1.** Stores at decimal 64 and 533 to two private stack slots violate the packet's no-store requirement. Routes 1 and 2 explicitly stop at expression despite tracing both emissions and the horizontal reduction.
- **P2.** Both submitted groups preserve the scalar RAX subtotal and require aligned RDI at 96. Route 1 assumes aligned `x+8` directly. Route 2 assumes aligned `x+8*(i+1)`. With the shared `i%64=0` premise both require `x%32=24`. This covers only d=1 of the actual phases starting at i=63+d. The arithmetic generalizes to an aligned cursor in other phases, but the exit remainder there is `(m-i)%64`, so the stated `m%64` cannot be carried over. Neither proof discharges the special entry at 105.
- **P3.** Route 2 explicitly distinguishes phase-independent progress from cleanup at `i%32=31`. Route 1 also recognizes this mismatch and claims expression only. Route 3 gives `rcx=m-p` at 376. At p=31, m=63 this sets RCX to 32, so SUB at 370 leaves zero and JB at 374 fails to exit despite no group remaining. The actual binding is `m-p-32`.
- **Q1 and Q2.** All three preserve outer query and boundary roles in prose. Q1 excludes the endpoint words. Q2 uses the aligned middle, a multiple of four words, and the byte counter reserved one group ahead. Read the incoming sum as the middle prefix **plus** the two peeled strips, separate from R11D. Route 2 allows this fixed subtotal without specifying its value. All three derive the increment for an arbitrary seed and the wrap recovery at 1093. Establishing the edge masks and initial seed remains a function obligation.

## Checks and limits

I compared the saved route 1 plane graphs for P1–P5 and Q1–Q2 and route 3 graphs for P3–P5 and Q1–Q2 against decoded operations at both placements. I checked the input offsets, gate operands, final planes and high nodes, independently cancelled the weighted coefficients on route 1 graphs and matched route 2's origin lists. These were in-memory static checks. I did not execute author scripts or test new binaries. Trust still includes decoding, Python assertions, selected instruction semantics, table bytes, scalar and flag reasoning, and correspondence between the proposed maps and actual live state. The scripts specialize register roles, address bases and control boundaries by case. They do not establish those premises from function entry.

Review time was approximately 225 seconds elapsed, 17:05:06–17:08:51 UTC on 26 December 2026, including the static comparisons.
