# Native Arm64 confirmation

**The assembly history had the lowest worst-case ratio on the two tested machines.** At the final checkpoint its slowest relative class took 0.615 times the local reference time. The Rust history reached 1.044. Different classes and hosts set the maxima. The Rust excess of 4.4% falls inside the 5% materiality band.

[Registration](registration.md) · [Host](host.txt) · [Executable manifest](manifest.json) · [Native checks](check.log) · [Joint scores](joint.tsv) · [Changed order](joint-repeat.tsv)

## Frozen histories

The comparison uses the accepted implementations from 32adb13 and the original shared C adapters. A is Rust, B is LLVM IR, C is CLIF and D is assembly. The original author sessions and AMD64 results predate native access. A and D kept the same Arm step across both AMD64 tuning rounds. The cost column measures the original sessions with the shared tools available. The native evaluation is a separate charge.

Each column below maximises the median paired time ratio over both placements and the four required request classes. Each denominator is the pilot release Rust executable on the **same** machine, placement and seed. The joint column takes the larger maximum. Lower is better. The [joint table](joint.tsv) also gives every class and the identifiers of both actual binaries. The repeat changes only Arm run order. It is distinct from the independently authored caller repeat.

| Checkpoint | Author s | AMD64 | Arm64 | Joint | Joint with Arm repeat |
|---|---:|---:|---:|---:|---:|
| Rust port | 93.4 | 0.880 | 0.987 | 0.987 | 0.988 |
| LLVM port | 80.5 | 0.873 | 0.728 | 0.873 | 0.873 |
| CLIF port | 118.6 | 0.982 | 0.881 | 0.982 | 0.982 |
| Assembly port | 66.6 | 0.729 | 0.639 | 0.729 | 0.729 |
| Rust initial value | 134.6 | 0.936 | 0.989 | 0.989 | 0.993 |
| LLVM initial value | 125.5 | 0.896 | 0.729 | 0.896 | 0.896 |
| CLIF initial value | 160.1 | 1.129 | 0.904 | 1.129 | 1.129 |
| Assembly initial value | 112.5 | 0.793 | 0.637 | 0.793 | 0.793 |
| Rust sparse shift | 198.5 | 0.817 | 0.989 | 0.989 | 0.991 |
| Assembly sparse shift | 194.4 | 0.790 | 0.628 | 0.790 | 0.790 |
| Rust active span | 267.7 | 0.764 | 1.035 | 1.035 | 1.043 |
| Assembly active span | 280.3 | 0.654 | 0.574 | 0.654 | 0.654 |
| Rust local tuning | 355.9 | 0.764 | 1.035 | 1.035 | 1.043 |
| Assembly local tuning | 383.3 | 0.630 | 0.574 | 0.630 | 0.630 |
| Rust alias caller | 406.5 | 0.757 | 1.044 | 1.044 | 1.044 |
| Assembly alias caller | 444.9 | 0.615 | 0.591 | 0.615 | 0.615 |

At a common budget of 165 author-seconds, D had the lowest maximum and B the next lowest. Unchanged LLVM IR was competitive on both targets and would be the most interesting additional history. Its initial Arm machine check required the revised verifier. C's initial-value version missed even the reference by 12.9% on AMD64 sparse. The [original registration](../scored.md) restricted full histories to A and D. Native access came after disclosure, so neither B nor C was promoted retrospectively. At 410 seconds only A had delivered the final API. At 450 both had. Assembly took 38.4 more author-seconds across the history and won the worst-case comparison. These two observations cannot price a general tradeoff between engineering effort and execution time.

| Final accumulation | Dense | Sparse | Short | Carry |
|---|---:|---:|---:|---:|
| Rust on AMD64 | .504 | .504 | .757 | .502 |
| Rust on Arm64 | 1.015 | 1.044 | .719 | .965 |
| Assembly on AMD64 | .457 | .514 | .615 | .526 |
| Assembly on Arm64 | .442 | .467 | .591 | .454 |

On Arm the direct paired D/A ratios were .433–.434 dense, .443–.447 sparse, .811–.821 short and .468–.473 carry. D led across the four Arm classes. AMD64's ranking depended on the class. The independently repeated caller edits had joint maxima of 1.044 for A and .623 for D. The earlier-step controls reached .840 and .685. In particular, a slower AMD64 step could coexist with a better two-target maximum in the Rust control. The Arm masked counter chosen for its proof was consequential.

## What was worth changing on Arm?

**The overrides selected to make checking easier had opposite effects.** On the initial caller A's unchanged widening code took about 26% less time on dense than its masked release but 7% more on short. C's original byte-carry code took about 76% *more* time on dense than its widening override but 13–14% less on short. The revised checker now covers the portable forms. Proof recovery alone does not decide which implementation to ship.

For the [supplement](supplement.jsonl), change only the Arm step and keep the incumbent AMD64 counterpart. [Training](train.csv) and [nomination](nominations.log) preceded reserve timing. Each candidate got three paired trials at each placement on the active caller. The [first run](reserve.tsv) supplies the comparison below. Each entry gives the worse placement's median relative to that arm's incumbent.

| Arm step / caller | Dense | Sparse | Short | Carry | Decision |
|---|---:|---:|---:|---:|---|
| Original widening Rust / active | .756 | .758 | 1.055 | .743 | Failed short guard |
| Same / final | .771 | .747 | 1.040 | .756 | Exploratory only |
| Four-word assembly / active | .774 | .805 | 1.001 | .867 | Confirmed |
| Same / final | .793 | .799 | .998 | .877 | Confirmed |

The Rust rejection is close to the threshold on active. The short regression recurred on the [second run](repeat.tsv), reaching 8.4%. After the caller edit the same substitution would have met the rule in isolation and brought the joint maximum down to .785. Revisit this decision at the changed caller. Preserve the original nomination. The assembly candidate saved 20.7–21.4% on final dense and 20.1–21.4% on sparse, while AMD64 short still set the joint maximum of .615. The change is useful for Arm throughput even though it leaves the worst case fixed.

The [Rust body](AactiveAlt.asm) is 152 bytes versus 116. The old checker stops at CINC. The restricted second checker passes all eight paths per link. The [assembly](quad.S) grows from 76 to 164 bytes. Both checkers pass ten paths per link with [three cuts](quad.json). Given the remaining count at most 4097, bit 63 of its difference from four indicates a short remainder. Non-setting loop control preserves C. Each pair of loads precedes the corresponding stores. The loop consumes four words, then handles up to three shared words and the remaining single-input tail. Zero-store transfers advance rank. The [linked disassembly](DactiveAlt.asm) uses caller-saved integer registers only. Both callers, two placements and both alternatives passed the operand audit, native oracle and second checker. These new links were inspected by the evaluator, outside the earlier independent audit. The public caller still has no linked proof.

**Transfer now has an origin measurement.** A separate [paired replay](origin.tsv) compared both Arm source strategies with their own language pilots at level zero. The split Rust source took .911–.918 on dense. The live-flag assembly took .443–.448. Both met the rule on the originating machine. On AMD64 the exact Rust source failed the rule while the assembly idea transferred with ISA-specific control changes. See the [original independent sessions](../transfer/report.md). This follow-up used already disclosed requests and changed none of their scores.

## Native evidence and limitations

The [host](host.txt) was a 16-core little-endian AArch64 EC2 guest, CPU implementer 0x41, part 0xd4f, revision 1, running Amazon Linux 2023. The harness requires GLIBC_2.38, while the guest provides 2.34. For dynamic executables we explicitly ran the matching Debian 2.41 loader with the sysroot libc in a private directory. The ELF bytes and linked addresses are unchanged. Static diagnostics ran directly. No system installation or clock adjustment. CPU 6 had no SMT sibling. The guest exposed no frequency governor. No steal ticks were recorded during the main blocks. This cannot exclude frequency, virtualisation or shared-cache effects. The two hosts also differ in system software, so the comparison estimates these deployments.

All [67 checks](check.log) matched the recorded results. They comprise the original 44 Arm link records, eight supplemental, two pilot, eleven diagnostic and two fixed library executables. The fixed 10,000-request outputs matched byte-for-byte by SHA-256. The first run of the wrapper had incorrectly expected printed text from the silent CLIF demo. Its exit code supplies the result. The corrected wrapper reran the full set. The separate transfer replay [rechecked](origin.log) eight layouts including two newly linked assembly pilots. Local cross-build tooling also runs the original QEMU prechecks. Every native result and timing here was obtained directly on Arm.

[Calibration](calibrate.csv) used nine identical-executable pairs per placement with median differences below 1% for all four classes. [Reserve](reserve.csv) and [repeat](repeat.csv) each contain 522 invocations with eight warmups and 190 timed batches per class. Both include reference duplicates. Seeds 360701–360709 identify blocks, 360800 checks correctness. The TSVs report median paired ratios, median absolute deviations, and median nanoseconds per call. [Class definitions](../bench/oracle.md) and timed boundaries are unchanged. The timed entry is disjoint accumulation, including its final capacity and copy. Seeded and exact-alias entry points were tested separately.

Charge this work separately from the matched history. Host inspection through cleanup took about 354 elapsed seconds from 13:49:16 to 13:55:10 UTC on 28 December 2026. That includes staging, one evaluator, both refinements, local checks, transfers, native runs and analysis. A reused the earlier source and mapping. D's new assembly and mapping and the shared build wrapper were written between approximately 13:50:18 and 13:50:49. Build and oracle times are in the supplement. No matched author-effort estimate for these refinements. Provisioning, money costs, reporting after cleanup and independent review of any future deployment are outside that interval.

## Reproduce

For analysis alone run `python3 native/score.py` from the Experiment 36 directory. It checks the oracle log and identifies every timing sample, then regenerates the five derived tables. For execution, use a disposable checkout with the [scored binaries](../results/README.md), [pilot](../pilot/report.md), [fixed](../fixed/report.md) and [diagnostic](../ir/README.md) builds present. Use an authorised native Arm64 host with Python 3, tar and CPU 6 available without SMT. Set `arm` to its SSH alias. Authentication stays on the local machine. The temporary staging directory was removed after the original run.

```bash
set -eo pipefail
p=../../.lake/e35env/bin/python
"$p" native/prepare.py > native/supplement.jsonl
"$p" native/origin.py build
python3 native/bundle.py
work=$(ssh "$arm" 'umask 077; mktemp -d "$HOME/darlington36.XXXXXXXX"')
[[ "$work" =~ ^/[a-zA-Z0-9_./-]+/darlington36\.[a-zA-Z0-9]{8}$ ]]
ssh "$arm" "cd '$work' && tar xzf -" < build/native.tar.gz
tar cf - native/origin.{py,json} build/origin/Mbase/aarch64/bench{0,32} |
  ssh "$arm" "cd '$work' && tar xf -"
ssh "$arm" "cd '$work' && python3 native/run.py check" > native/check.log
for stage in calibrate train; do
  ssh "$arm" "cd '$work' && python3 native/run.py $stage" > "native/$stage.csv"
done
python3 native/score.py preflight > native/nominations.log
for stage in reserve repeat; do
  ssh "$arm" "cd '$work' && python3 native/run.py $stage" > "native/$stage.csv"
done
ssh "$arm" "cd '$work' && python3 native/origin.py measure" > native/origin.csv 2> native/origin.log
python3 native/score.py
ssh "$arm" "test -f '$work/native/manifest.json' && rm -r -- '$work'"
```

The [packager](bundle.py) checks frozen input digests and bundles only the selected executables, fixed test data, runtime pair, manifest and runner. Cross-generated paths are relative. The [native runner](run.py) refuses non-AArch64 hosts and verifies the package contents. It needs actual Arm hardware. An emulated process reporting AArch64 would invalidate the experiment.
