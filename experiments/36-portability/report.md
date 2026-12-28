# Experiment 36 — The economics of portability

**A second architecture cost more on the repeated caller edit, even when the new Rust source was shared unchanged.** The two matched trials added 13.4 and 14.2 agent-seconds for Rust, 22.2 and 26.1 for separate assembly. Earlier, the smallest Rust and LLVM changes had signed differences close to zero. The size and nature of the edit mattered.

**The strongest evidence for sharing came from verification.** Separate native implementations used the same mathematical argument. One change to the checker and its mappings recovered every initially unresolved release leaf. It also worked on two fresh, specifically targeted bodies. It still could not establish correspondence for the later Rust intrinsic loop.

**Assembly led the [native two-host comparison](native/README.md).** At the final checkpoint the worst ratio to the local release Rust reference was 0.615 for assembly and 1.044 for Rust. Assembly cost about 38 more author-seconds across the history. The joint maximum came from AMD64 short requests for assembly and Arm64 sparse requests for Rust. Neither principal client has a complete machine proof.

[Plan](../../experiment-36-portability.md) · [Registration](registration.md) · [Scoring](scored.md) · [Reproduction and data](results/README.md) · [Independent review](review.md)

## 36.1–3 · Establish the comparison

The [principal contract](contract.md) is exact unsigned addition with explicit metadata, capacity and error priority. The common [client](bench/client.c) owns validation, comparison, normalisation and the public ABI. The language arms own the arithmetic worker and later the initial copy, active fold and commit. This measures changing a library behind a shared caller. The compiler never sees the linked caller and worker together. No result estimates a complete rewrite in each language.

| Calibration | AMD64 | Arm64 |
|---|---|---|
| Inherited two-word modular library | Rust and assembly, 9/9 linked entries each, native tests | Same coverage, including adapter call, native and emulated tests |
| Exact runtime-length pilot | Rust and assembly, 6 and 4 segment paths | Rust and assembly, 6 and 4 segment paths |
| Scored initial exact addition, first checker | LLVM and assembly | Rust, CLIF and assembly |
| Same releases, second checker | All four | All four |
| Final exact addition, both checkers | Assembly | Rust and assembly |
| Final public client | Oracle and review | Native and emulated oracle, review |

The [fixed port](fixed/report.md) kept Rust source and the C adapter, rewrote eight assembly leaves and added Arm ABI and instruction handling. All four links passed 10,000 requests apiece. Twenty faulty rebuilds failed and four harmless variants passed. This bounded case cost about 491 agent-seconds including setup and review, with inherited AMD64 machinery. It exercises multiplication and a real call but cannot predict the cost of induction.

The [Lean model](proof/README.md) proves prefix arithmetic, carry, termination measures, the address-level frame including exact first-input aliasing, comparison, trimming, batch capacity and publication. [Live.lean](proof/live.md) separately proves the changed fold invariant and commit for an arbitrary previous destination. Independent [oracle arithmetic](bench/oracle.md) uses bounded 128-bit column totals and a single carry pass. That is exact on this domain. Both zero-length and maximum requests, leading zeros, invalid suffixes, late overflow, protected pages and ABI samples are covered. The final links passed 4,867,914 individual checks per layout and target, many of them canary comparisons.

The [pilot checker](pilot/report.md) proves transitions between concrete cuts for arbitrary legal lengths through 4097. A store advances a prefix by one word. A zero-store transition must increase a finite rank. The connection to the Lean store rule relies on the [reviewed projection](review.md) of private stack and symbolic words, including preloaded limbs. Lean does not check the decoder, ELF mapping, Triton semantics, solver queries, ABI bridge or emitted Rust. No automated proof covers the new seed, fold, publish or full variable-length caller. The principal public comparison is at tested assurance throughout. Stronger worker results are reported independently.

[Matched state recovery](map/report.md) took 16.28 seconds without the map and 15.66 with it, including a changed register and cut. First recovery itself took 11.32 and 11.47. Charging even the measured reconstruction proxy erases the nominal benefit. This is one small AMD64 mapping. An Arm mapping trial and a reverse-direction initial port remain open.

## 36.4 · First delivery and port

Authors first saw the [AMD64 packet](workers/baseline.md), then their own [port packet](workers/port.md). First-port seconds include the second target's checks, any retry and recording the decision. Each pair of byte counts covers the deployed step symbol alone. A check mark requires both layouts and inspection. A dash is an open machine proof. All releases and unchanged portable controls passed the oracle.

| Arm | AMD64 s | Add Arm64 s | Both s | Bytes AMD / Arm | First checker AMD / Arm | Final port decision |
|---|---:|---:|---:|---:|---|---|
| [A Rust](workers/A/base/port.log) | 62.14 | 31.27 | 93.41 | 275 / 116 | — / ✓ | AMD widening and pairs, Arm prior masked scalar alternative |
| [B LLVM](workers/B/base/port.log) | 47.77 | 32.72 | 80.50 | 105 / 108 | ✓ / — | Identical IR, alternate carry also unsupported |
| [C CLIF](workers/C/base/port.log) | 61.86 | 56.75 | 118.61 | 120 / 148 | — / ✓ | Arm widened arithmetic replaces byte carry |
| [D assembly](workers/D/base/port.log) | 39.91 | 26.68 | 66.59 | 71 / 76 | ✓ / ✓ | Two schedules, shared index and carry invariant |

All three portable workers lowered unchanged on the first port. Proof coverage drove the A and C overrides. The unchanged Arm bodies were 152 and 132 bytes respectively. A's timestamped first control passed testing about 17 s into the port and C's about 36 s in. The remaining roughly 14 and 21 seconds included the alternative, recheck and notes. The other logs do not isolate every stage. These are independent short sessions, with first-target learning carried forward. D's quick initial translation gives little reason to assume every assembly edit will be cheap.

The [lowering pilot](ir/README.md) separates reduced LLVM 19 passes from a full O3 control and compares CLIF 0.139.1 settings. Reduced LLVM retained one word per trip on AMD64, full LLVM and Rust paired words. Expressing carry as a bit elicited ADC even with reduced passes. CLIF speed folded the index scale on both ISAs. Its AMD64 frame and Arm64 narrow extension complicated correspondence. LLVM IR preserved a single source here. CLIF's speed and size-oriented settings produced identical diagnostic objects. Rust used LLVM 23, so language and backend version effects cannot be separated. The original release lacked native Arm measurements. The subsequent [two-host results](native/joint.tsv) favour LLVM as a candidate for a new history. Its joint ratio at the first edit was .896 against CLIF’s 1.129. Both remain first-edit comparisons.

## 36.5–6 · Recurring cost and divergence

Fresh matched sessions started from the same accepted checkpoints. Each premium is dual minus single, divided by single for the percentage. All mandatory submissions met the 150 s matched cap. Sessions include implementation, local building, testing, attempted worker checks, inspection and notes. [Raw clocks](results/sessions.tsv) and [independent evaluation](results/coverage.tsv) keep those charges separate.

| Change | Arm | AMD64 alone s | Both s | Premium s | Relative |
|---|---|---:|---:|---:|---:|
| [Initial value](workers/extend.md) | A | 43.16 | 41.17 | −1.98 | −4.6% |
| | B | 47.80 | 44.99 | −2.81 | −5.9% |
| | C | 35.62 | 41.52 | +5.89 | +16.5% |
| | D | 31.13 | 45.90 | +14.77 | +47.4% |
| [Alias caller](workers/publish.md) | A | 36.39 | 50.61 | +14.22 | +39.1% |
| Independent repeat | A | 32.99 | 46.38 | +13.39 | +40.6% |
| Alias caller | D | 35.50 | 61.55 | +26.05 | +73.4% |
| Independent repeat | D | 31.75 | 53.96 | +22.22 | +70.0% |

The initial copy and canonical length were shared across targets in A–C. The single A author retried after unexpected vectorisation. Signed differences include implementation choices and session variation. A negative premium here cannot establish a saving from adding an obligation.

The [distribution change](workers/shift.md) rewarded a local Rust carry intrinsic. The [active representation](workers/active.md) then kept an initialised span, zero-filled gaps, appended any carry and trimmed only at the end. This eliminated repeated scans of high zeros while sometimes carrying a long padded prefix through later additions. The [schedule round](workers/tune.md) selected six-word groups on AMD64 for D. Its Arm implementation still uses single ADCS steps. A kept four-word ADC chains and the separate scalar Arm worker.

The caller extension broke the earlier disjoint-output assumption. Both histories already consumed inputs into disjoint scratch before any commit. The new publish boundary checks capacity before the first store. It preserves the output on late failure, including when it holds the first input. No step rewrite was needed. A shared the new source verbatim. D needed two implementations. Both single D submissions used REP MOVSQ and both dual authors used an explicit AMD64 copy loop. This confounds the premium with who wrote the code. Their short-request ratios differed markedly, around 0.91 versus 0.62.

The [earlier-schedule controls](workers/prior.md) cost 46.91 s for A and 48.00 for D on two targets. They retain the same new fold interface but substitute the original steps, including unchanged Rust on Arm. They are constructed controls because A had split before that fold existed. Relative to these, the two later dual sessions differed by −0.53 to +3.70 s in A and +5.96 to +13.55 s in D. The latter includes the larger proof. There is no replicated estimate of divergence alone. A commit-only edit offers little opportunity to observe duplicated repairs to the inner loop.

### AMD64 performance at cumulative cost

Each entry is the worse of the two placement medians for paired complete-request time divided by the frozen [release Rust reference](pilot/step.rs). Lower is better. The four classes are equally required. Worst is the maximum over them. Times are cumulative author seconds with the common infrastructure available. At each new mandatory API the earlier version ceases to qualify. All rows retain their actual Arm partner. The paired regimes are [early](results/early.tsv) and [late](results/late.tsv), including median absolute deviations, per-call times, errors and isolated kernel results.

| Accepted checkpoint | s | Dense | Sparse | Short | Carry | Worst |
|---|---:|---:|---:|---:|---:|---:|
| A port | 93.41 | .692 | .793 | .880 | .603 | .880 |
| B port | 80.50 | .599 | .722 | .873 | .580 | .873 |
| C port | 118.61 | .923 | .982 | .918 | .838 | .982 |
| D port | 66.59 | .465 | .611 | .729 | .474 | .729 |
| A initial value | 134.58 | .689 | .936 | .896 | .602 | .936 |
| B initial value | 125.48 | .602 | .890 | .896 | .611 | .896 |
| C initial value | 160.13 | .927 | 1.129 | .915 | .840 | 1.129 |
| D initial value | 112.49 | .466 | .793 | .768 | .468 | .793 |
| A sparse shift | 198.53 | .392 | .643 | .817 | .386 | .817 |
| D sparse shift, retained | 194.44 | .466 | .793 | .768 | .468 | .793 |
| A active span | 267.70 | .446 | .492 | .764 | .441 | .764 |
| D active span | 280.26 | .489 | .552 | .654 | .497 | .654 |
| A local tuning, retained | 355.86 | .446 | .492 | .764 | .441 | .764 |
| D local tuning | 383.33 | .427 | .512 | .630 | .490 | .630 |
| A alias caller | 406.47 | .504 | .504 | .757 | .502 | .757 |
| D alias caller | 444.88 | .457 | .514 | .615 | .526 | .615 |

At 165 seconds all four had the initial value API. D had the lowest worst-class ratio. At 410 seconds only A had completed the final API in these trajectories. At 450 both had, and D had the lower worst-class ratio. A's final isolated kernel had a better worst placement (.368 versus .386). On complete requests even the ordering changed by class and placement. The two independent dual caller repeats gave worst ratios .763 and .623. Time the whole request.

All timing uses the common eight-operand accumulation path, including validation, scratch preparation, calls, normalisation and output. Seeded and alias-specific calls were tested only. The same disjoint accumulation entry continues through the new fold and publish routines. Changing the client level can alter code layout and inlining even on that path. The table cannot isolate a source change from all such effects. Both final deliveries require 4,097 scratch words (32,776 bytes), no worker heap or feature dispatch. Final step, seed, fold and publish sizes sum to 639 / 440 bytes on AMD64 / Arm64 for A and 424 / 332 for D. Including measured public adapters gives 1,448 / 1,324 and 1,233 / 1,216 bytes, excluding padding, runtime, comparison and other internal code.

Three observations matter for the choice of policy.

* Against its own seeded predecessor, the Rust override reduced sparse time by about 31% on both placements. Active spans reduced it a further 24% in A and 27–30% in D. In A dense and carry costs rose about 14% on adopting that mandatory representation. The shift did change which decision paid.
* D's six-word schedule cut dense time by 5.9% and 26.3% versus its active predecessor. The first placement is close to the margin. [Repeat](results/repeatLate.tsv) and [quiet repeat](results/quiet.tsv) support the ordering. Both training rejections were missed opportunities on the primary reserve. D's four-word shift and A's eight-word tuning alternatives met their target and regression rules there. Their checker refusals remain open and their results were never substituted into the histories.
* The initial seeded C regression on sparse requests reached 13% versus reference. Both the change in the common adapter and worker choice matter. A single source-port result predicts neither the class ranking nor the cost of subsequent API changes.

### Native confirmation on both machines

The [Arm64 follow-up](native/README.md) replayed all 44 original Arm link records on a native EC2 guest and timed the frozen pairs after the maintenance sessions. The guest used the cross sysroot loader and libc. No relinking was required. The previous cost measurements still describe the original workflow, including emulated checks. The [joint table](native/joint.tsv) takes the maximum across both machines after normalising to each machine’s own baseline.

| Final history | Author seconds | AMD64 worst | Arm64 worst | Joint worst |
|---|---:|---:|---:|---:|
| Rust with local overrides | 406.47 | .757 | 1.044 | 1.044 |
| Separate assembly | 444.88 | .615 | .591 | .615 |

In a separate Arm tuning round the [four-word assembly loop](native/quad.S) reduced final dense time by 21% at both placements. The AMD64 short workload still set the joint maximum. Restoring the portable Rust step would have helped final dense requests by 23% and brought the joint maximum to .785. It missed the earlier caller’s short-request guard, so this remains an exploratory result. The original proof-driven decision deserves review when the caller changes. The follow-up adds about 354 seconds of shared evaluation through host cleanup, separately from author costs.

### Cost ledger and limitations

Totals for the actual trajectories were 406.47 s A, 125.48 B, 160.13 C and 444.88 D over their respective horizons. These include failed attempts and tuning. For any one history with a shared service cost P, the corresponding total is P plus that history’s seconds. Counting the entire feasibility campaign once as P would add up to about 3,600 s to each standalone estimate, including research controls. It is an upper scenario for observed preparation, not a replacement cost for inherited infrastructure. For A and D respectively the initial AMD64 delivery cost 62.14 and 39.91 s, first port 31.27 and 26.68, mandatory dual edits 160.94 and 193.28, and exploratory rounds 152.13 and 185.02. The nominal full-history difference is about 38 s. It is smaller than the separate verifier intervention and highly dependent on this edit sequence.

* Feasibility ran from 12:58:47 to 13:12:36 UTC for the coordinator, about 829 s including checker, packet design, timing driver and integration. Parallel fixed port, Lean, IR, map trials and independent review cost about 491 + 360 + 450 + 32 + 225 s. The common harness author overlapped preparation and release. Its own clock was not isolated. Charging a conservative 20-minute component allowance as an upper estimate gives under 3,600 aggregate seconds for feasibility. This estimate includes the fixed control and diagnostics. No full cold-start price for installing tools, writing Experiment 35 or developing the underlying ISA models is available.
* [Measured sessions](results/sessions.tsv) totalled 2,463 s. They include 1,627 s for implementations and maintenance with controls and replications, 452 s for ten transfer attempts, 52 s preparing transfer material, 271 s for the intervention and 61 s for the two additional bodies. The four product trajectories account for about 1,137 s of the 1,627. The live proof and scored independent review add 120 and 240 s. Charging the coordinator once from 13:12:36 to the 13:41 UTC reporting checkpoint adds about 1,704 s including evaluation, checking and waits. That puts the scored campaign at about 4,527 agent-seconds through that checkpoint, within the eight-hour ceiling. Component ceilings are bounds, never substituted completion times.
* The [identity audit](results/identities.log) independently rebuilt every linked record and bound all 1,620 timing observations to their binaries. The [evaluation ledger](results/coverage.tsv) includes 3.59 s generating workers, 27.09 s compiling common C, assembling padding and linking, 24.25 s total build CPU, about 84 s in correctness trials including emulation, and 18.43 / 35.38 s applying each checker across the reserve links. These are observed evaluation costs within the coordinator interval. Parallel tasks overlapped. Avoid adding them again. Agent wall intervals cannot distinguish thinking, tool waits and reviewing exactly. No token or price meter. Per-stage build times on a warm host say little about clean compiler infrastructure.
* Sessions were isolated by instruction on a shared filesystem. The A shift author also read the common benchmark sources. That author saw the generator and caller structure before the representation round. The independent seeds and results were withheld. Treat this round as exploratory. Checker engineering began once the initial submissions were frozen, in parallel with later tasks. The developer had access to base releases only by protocol. The two fresh exercises and ten transfer sessions started after the repair freeze.

## 36.7–8 · Reusable evidence and decisions

The [transfer trial](transfer/report.md) compared no material, code, explanation, both and both plus a checked fact. The unchanged Arm Rust loop failed the AMD64 performance rule. All five adaptations recovered a useful split traversal on reserve, including independent discovery. One was declined on training evidence. All five assembly authors found a flag-preserving schedule, confirmed and passed both worker checks. With one author per condition and easy rediscovery, there is no demonstrated marginal return from supplying the small lemma or the winning implementation.

The [second verifier](repair/report.md) adds restricted private saves and restores, parity and remaining-count facts, feasibility checks and three Arm instruction forms. Three specialist maps took 19.91 s within that intervention. Under this version even the original portable Arm controls pass. The alternate Rust worker and unchanged CLIF could have stayed shared at this assurance level. That is a retrospective option. It does not give them the performance of the nominated pairs.

[Independent review](review.md) reproduced 80 accepted link records with the frozen checker and 116 with the revised checker, out of 142 records with 31 distinct worker bodies. No previous positive was lost. The [two new probes](fresh/results.md) moved from refusal to acceptance on both placements. They target particular features and were authored with the new interface visible. The less directed Rust transfer trials all remained unresolved. A's late AMD64 map is missing frame, grouped remainder and partial-register obligations. The original shared Rust checkpoint with the final caller does pass the revised checker on both targets, at a worse AMD64 worst ratio of .840. D's final six-word loop already passed the original interface.

**Two false acceptances changed the trust assessment.** A segment override escaped the pilot before its freeze and was blocked before scoring. The scored review found a second case. Both automated versions could accept a load overwriting preserved D8. The [new operand restriction](bench/operands.py) allows only reviewed integer state on Arm64. It rejected that mutation and [reproduced](results/operands.log) all 44 Arm64 reserve link verdicts plus both Arm pilots. Manual operand review had excluded that form in every delivery. Keep the original results conditional on the reviewed subset. The 20 negative controls passing did not establish checker soundness.

**Decision.** Keep the common semantics, small worker interfaces, exact linked checks and reusable machine rules. Preserve portable controls alongside any local overrides. A general typed IR or verified thin lowerer has no demonstrated payback here. The concrete next verification target is composition across calls with changing live lengths, scratch, stack and late failure. A focused check should derive register effects from operand forms, account for partial registers and cover grouped tails. At a budget of 450 author-seconds, choose assembly for the measured worst-case objective on this workload. A fresh LLVM history would test whether one shared implementation can sustain its early two-host performance after the representation and caller changes.
