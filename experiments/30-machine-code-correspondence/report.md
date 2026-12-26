# Experiment 30 — The cost of establishing machine-code correspondence

[Plan](../../experiment-30-machine-code-correspondence.md) · [Registration](registration.md) · [Executable identities](cases/report.md) · [Review decisions](review.md) · [Reproduction](reproduce.md)

**All six final checkers established the local claim for six of seven independently selected representatives.** Including authoring and review, they first reached that coverage in 11.3–18.5 active minutes each. Four managed it at the initial checkpoint. All six missed the same hand-written LLVM IR family. One additional rule for interpreting a loop counter recovered all three related workers in a separate diagnostic.

The main expense was discovering and reviewing the correspondence rules. Rechecking the 68 original linked files with a final checker took **0.27–0.81 seconds** inside the checking calls. The important qualification is scope. Each result assumes specific incoming register meanings and covers one complete packed iteration. Extending two examples through entry, cleanup and return required another three to five minutes of author work per function.

## What counted as a result

[Experiment 29](../29-portable-verification/report.md) checked the contents of two permutation tables, but the original checker could not connect their use to the full loop on any of 46 newly linked packed binaries. Here those 46 links contribute 23 workers. With the earlier discoveries and pilot workers we have 34 workers at two placements. All 59 pre-existing binary identities matched. Nine additional placements used the same worker objects. Every comparison holds the implementation fixed.

The task was to retain odd 64-bit words in order, count them and add them modulo 2⁶⁴. The evaluator nominated the main loop independently. Starting from a valid prefix and enough input and output, the checker had to follow every unrolled group. This includes computing each mask, reading and consuming the actual row, preserving both halves of every committed word, bounding every store, advancing the cursor, carrying the sum and choosing the correct successor. The loop must continue exactly when another complete iteration fits. A false acceptance of a faulty iteration disqualifies the version. An unknown leaves the obligation open.

* [Lean argument](Iteration.lean) and [bindings](data/tables.json.gz) reuse Experiment 29's table theorem and prove ordered composition, count, wrapping sum and the largest store end over arbitrary sequences of four-word groups. Extraction found two distinct tables across the 68 binaries. Supplying the right groups and physical operations remains a separate obligation.
* [Independent evaluator](roles/review.md) checked the actual effects and branch domains under [manually established roles](roles/protocol.md), using GNU disassembly and 1,096 symbolic passes across input-length residues. All 68 links passed. [136 traced calls](cases/report.md) confirmed these premises occur, including adjacent empty and full groups. These checks did not fill missing arguments for an author.
* [Fresh reviewers](data/review/) inspected the author rules and their applications, then reviewed changes incrementally. We also checked all reported [addresses and register meanings](role_audit.py). Trust the instruction interpretations, decoders, ordinary loaded image and stated ABI and memory premises. The Lean result does not prove the x86 execution or the checker implementations.

## How much transferred?

Three matched pairs started from the same three public examples, existing tools and statement. T was asked to use instruction templates and D to follow data flow. Each author had ten minutes initially. We then released three batches in rotated order, with three minutes per repair and the author's previous source retained. We froze all four versions before scoring them on seven previously unreleased groups. They include Rust, hand IR and assembly and one to eight four-word groups per iteration across the full corpus. The larger set of 27 held-out workers includes relatives. Only one seeded representative per group counts towards the primary comparison.

![Audited coverage and cumulative effort at four checkpoints in each matched pair. All end at six of seven representatives.](coverage.svg)

The figures show active time through CLI exit plus packet preparation and independent review through that delivery. Both placements must qualify. Numbers in each sequence refer to construction and then the three repair windows. [Full curves](data/scores.csv) · [Per-worker results](data/coverage.csv) · [Open obligations](data/failures.csv)

| Author | Representatives out of 7 | Held-out workers out of 27 | First six, min | Final author + review, s |
| --- | --- | --- | ---: | ---: |
| T1 | 5 → 5 → 6 → 6 | 16 → 18 → 24 → 24 | 18.5 | 1,085 + 247 |
| D1 | 6 → 6 → 6 → 6 | 22 → 22 → 22 → 22 | 11.7 | 1,102 + 279 |
| T2 | 6 → 6 → 6 → 6 | 22 → 22 → 22 → 22 | 11.3 | 1,101 + 223 |
| D2 | 6 → 6 → 6 → 6 | 22 → 22 → 22 → 22 | 11.5 | 1,108 + 244 |
| T3 | 6 → 6 → 6 → 6 | 22 → 22 → 22 → 22 | 11.4 | 1,085 + 238 |
| D3 | 5 → 6 → 6 → 6 | 16 → 22 → 22 → 22 | 14.8 | 1,098 + 229 |

**There was little separation between methods.** D reached six first in pair 1, T in pairs 2 and 3. Final cumulative times summed over three replications were 3,979 s for T and 4,059 s for D. Much of this similarity reflects near-exhaustion of the budgets. The templates included symbolic register environments, affine cursor and branch calculations and checks on instruction effects. Data-flow authors used local instruction idioms. The experiment compared two authoring instructions whose implementations converged. It cannot rank pure sequence matching against symbolic execution.

[Before each release](data/before/), both routes already covered AD2 and HD2. All six first missed the same Rust loop, f261bc. It advances by two groups against a limit twice the number of complete eight-word blocks. The authors recovered that bound during the pointer release. The other pointer worker already had a recognised transition but its cleanup input base was missing from the early reports. [Repairs](data/repairs.csv) lost no previously admitted worker. Only T1 and D3 increased primary coverage after construction.

## What the checkers missed

**The common miss was a counter relationship.** In the three LLVM IR workers, R10 starts at twice the number of complete eight-word blocks. The prelude subtracts four, shifts by two, increments and clears the bottom bit. Every checker left R10 unresolved. The [separate repair](rescue.md) recognised this prelude and supplied one new initial value to T1 and D1. Their existing rules then checked the update and continuation. Both returned success on all 68 links and admitted no internal fault. The [arithmetic proof](Counter.lean) and repair took about 84 s combined, including diagnosis, testing and replay. The repair used MD2 after seeing the common failure. Its transfer to related MD1 and MD3 is useful evidence of a missing rule, with no claim to a fresh blind result.

**The handoff matters.** Four final checkers established preservation of unmentioned registers but left the cleanup length in RSI unnamed in two assembly workers. Reviewers differed about credit. We required identification of the remaining input wherever it was live. Crediting implicit preservation would raise those four from 22 to 24 held-out workers. It changes none of the seven representative decisions. [Adjudication](review.md) gives both readings and the original reviews. The last checker still at 22 under either reading, D3, explicitly refused both cases.

**Location was cheap here.** All 24 versions ignored the optional hint argument. Their answers were identical with the correct hints, without them and on the malformed-hint probes. Charging 109 s for the full set of sidecars therefore bought no extra coverage in the matched study. This measures the offer of hints. In a [separate diagnostic](locator.md), the exposed evaluator located every loop and table automatically in 0.305 s, yet only four of 27 unseen workers could use an unchanged register map from development. Supplying the actual roles gave 27 of 27. That evaluator had already seen the corpus. It shows the potential of a compact statement of live state, without establishing a benefit for authors who can infer the roles themselves.

## Faults and the surrounding function

No version accepted any of the [17 incorrect local transitions](faults/report.md). Each final checker covered the original for 15 of those 17. The two remaining faults were in an IR worker already outside coverage. Every refusal was an unknown. The [paired results](data/tests.csv) show no checker independently diagnosed a contradiction. Of seven valid edits on covered parents, five or six were accepted depending on checker. These tests leave room for undetected false acceptances.

Two changed back edges passed ordinary whole-call tests because cleanup processed the remaining words. Both violate the required continuation condition. In the other direction, all final checkers accepted the correct local loop with a faulty scalar tail or a bad final reduction. All refused the bad initial cursor. This is why the scope of an accepted claim must travel with it.

[Four extensions](surrounding.md) from the first pair checked the Rust packed worker and assembly AD1 from ABI entry through return, including short inputs. The additional authoring cost was 178–279 s each. All four passed at both placements and refused the relevant boundary faults. These arguments were specific to their assigned implementations. Their inspection was separate from the timed reviews. We have no comparable whole-function result for the unseen workers.

## What would stronger admission have cost in performance?

The [retrospective comparison](data/effects.csv) uses identical linked binaries and earlier measurements for the nine packed choices at each Experiment 29 deadline. Ratios are worst-class time relative to its ordinary Rust starter over both placements. Lower is better. Eight of nine choices at each deadline were held out in this study.

| Search deadline | Best tested | Best admitted by final checkers |
| --- | ---: | --- |
| 50 seconds | 0.407249 | All six admitted the fastest worker and all nine nominations |
| 105 seconds | 0.388276 | T1 admitted the fastest and all nine. The other five admitted eight and reached 0.391130 |

The best choices were held out. The difference for the latter five is about 0.74% in the historical ratios. Four of those five would admit the fastest worker under implicit preservation. Such a small timing gap is unresolved given placement and measurement variation. These are the opportunities retained among frozen choices. Running the checker live could change what authors search for.

## Cost and recommendations

* [Session costs](data/costs.csv) cover 24 checker author sessions, six reviewers and four extensions. These totalled 9,101 active seconds across overlapping sessions, plus 1.49 s of packet setup. Reported inference was 30,347,606 input tokens including 28,587,889 cached, and 280,386 output. T2's final session hit the time limit with source and usage recorded. Incomplete commands, inference CPU and monetary cost are unknown.
* [Machine observations](data/machine.csv) cover separate fresh processes in each mode. Final unassisted batches of 68 originals plus 28 controls took 0.51–1.10 s including process overhead. [Cached checks](data/cache.json) on 68 original receipts took 4–10 ms per unassisted portfolio at the median of 11 repeats. They trust the prior decision and verify identities. [Replays](data/bindings.json) agreed across releases. Wrong binary, checker and hint bindings failed.
* The cost curves include author and staged review effort. Common setup from 14:49 to the first launch at 14:54:41 UTC included the pilot and split. The [independent evaluator](roles/review.md) took another 302 s to develop and check. [Corpus preparation](cases/report.md), [fault construction](faults/report.md), shared mathematics, scoring, adjudication and reporting overlapped other work. Their elapsed intervals cannot be added as serial cost. Prior infrastructure cost and isolated coordinator effort are unknown. [Replay instructions](reproduce.md) separate repeatable checks from new inference.

**Keep the small symbolic rules and a record of live values at each boundary.** A register's meaning, especially how a count relates to input length, carried more information than an instruction address. Cache accepted arguments against exact bytes and premises. Have a changed lowering trigger a fresh replay and expose the first unresolved relationship.

Next, test whether a producer can supply a few **checked** relationships for unfamiliar counters and handoffs more cheaply than recovering them after lowering. Compare the same checker with those facts inferred, supplied and independently validated, or withheld. Charge the producer and validate from function entry. Use a new operation and new loop shapes. The present evidence covers one compaction strategy on one target and gives little reason to invest in a general machine language yet.
