# Independent native calls

[Procedure and decision rule](protocol.md) · [Bases and controls](primary/results.csv) · [Edits](derivatives/results.csv) · [Maintenance](maintenance/results.csv)

## Native results

[Combined scores](results.csv) contain 196 unique linked-worker keys across three cohorts, keeping the first occurrence of each fixed Rust reference. Of these, 194 passed both guard runs, 100 met the native performance rule, 77 had a slow cell, 17 had unresolved cells without a slow cell and two timed out. The denominator includes controls, edited Rust diagnostics and stress cases. For implementation commitment and edit rates use the study's separate eligibility criteria. [Edited Rust comparisons](edited.csv) use within-round ratios against each edit's own full Rust build, leaving the fixed reference scores untouched.

| Cohort and archived batches | Keys | Passed guards | Qualified | Slow | Unresolved | Busy rounds / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Primary](primary/raw.json.gz) | 64 | 62 | 22 | 40 | 0 | 25 / 935 |
| [Derivatives](derivatives/raw.json.gz) | 86 | 86 | 59 | 16 | 11 | 7 / 917 |
| [Maintenance and diagnostics](maintenance/raw.json.gz) | 52 | 52 | 25 | 21 | 6 | 8 / 1268 |

BHbaseM0 and BHbaseM3 hit the ten-second admission limit at each placement. This leaves correctness unknown for those tests. No timings were scored for them. Each admitted key completed 2107 B, 3052 C or D, or 6834 T checked calls per placement, 1,508,300 successful calls including repeated references. The greatest sampled changed stack depth was 2684 bytes for BHablateS3. Every timed key shifted by 32 bytes modulo 64. All cells retained seven rounds for each seed. See each cohort's cells.csv and seeds.csv.

Two comparisons illustrate sensitivity near the cutoff. In the three cohorts, respectively, [3 of 3](primary/identical.csv), [15 of 16](derivatives/identical.csv) and [0 of 1](maintenance/identical.csv) non-reference keys with both entire shared files identical to the fixed reference met the rule. CHorderRust had only three qualifying seeds in each short-input placement. DHbaseF3 had only three at placement 0 for short inputs. Their worst median ratios were 1.019 and 1.012. Distinct runtime addresses, round order and uncontrolled machine state remain possible sources of variation. These results caution against attributing each threshold crossing to generated code. No scoring repeats were run.

### Shared evaluation cost

| Cohort | Wall s | Check wall s | Timing wall s | Child CPU s | Driver CPU s | Peak child KiB | Peak driver KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 131.59 | 92.42 | 38.62 | 130.77 | 0.58 | 58964 | 23132 |
| Derivatives | 36.45 | 14.52 | 21.28 | 73.14 | 0.55 | 58920 | 26544 |
| Maintenance | 19.29 | 9.73 | 8.92 | 39.94 | 0.62 | 58932 | 25628 |

The three collection intervals used 187.32 s of wall time, with 68.82 s for the timing processes. Launch through loading and reporting addresses accounted for about 0.115 s within that timing cost. Caller builds took 0.286, 0.313 and 0.285 s respectively. The wall clocks include compilation, admission, timing and accounting through the last snapshot. Child RSS is a per-process high-water mark and excludes simultaneous totals. The study-only audit, scheduling change, replay and write-up occupied the window from about 17:34:24 to 17:41 UTC, overlapping collection from 17:36:00 to 17:39:08. Active inference seconds were unavailable.

GCC gave different whole-file hashes for the caller across builds. Two additional builds with the same flags differed in six bytes of a temporary object name in the local ELF symbol table and produced identical .text bytes. This diagnostic took about 0.6 s. Only hashes were retained for the original caller binaries, so cross-run code identity for those callers rests on the fixed source, flags and compiler. Each timed worker was checked against the actual admitted shared-file hash before and after its batch process. Fixed Rust reference hashes also matched across all three cohorts.

## Construction and public pilots

A separate native harness session began about 17:28 UTC on 26 December 2026. Only public material and the assigned contracts were needed for construction. This study-only setup reused the earlier caller designs, E31 assembly with a changed argument and result interface, and E31 Python timing logic. The C driver combines three independent arithmetic oracles and generates new pools. Historical implementation effort and token usage are unknown. The control and pilot wall intervals below are part of the shared development window through 17:34:24, about six minutes including planning, command waits, corrections and registration. They must not be added again to that interval. An initial smoke check with the three public assembly workers took about 0.72 s before formal controls. No scoring used that smoke check.

| Step | Wall s | Child CPU s | Peak child KiB |
| --- | ---: | ---: | ---: |
| [First controls](pilot-first/controls.json) | 1.358 | 1.340 | 58924 |
| [First pilot](pilot-first/raw.json.gz) | 3.618 | 3.549 | 58804 |
| [Revised controls](controls.json) | 1.342 | 1.326 | 58760 |
| [Revised pilot](pilot/raw.json.gz) | 3.689 | 3.628 | 58820 |

[Controls](controls.py) accepted three assembly workers and rejected eight injected faults on both runs. Faults covered an extra stack byte, one-past input, input write, clobbered nonvolatile register, set DF, wrong answer, excess output and bitmap scratch use. The first input-write fault hit the empty upper guard. The second deliberately waits for a nonempty read-only input. Between pilots the bitmap oracle got a correctly typed result buffer in place of stores through a cast from a 64-bit array. The check process also gained one protected replay of each timing input. [Reverse this patch](pilot-first/revision.patch) in a copy with `patch -R -p1` to recover the first caller and controls. Both pilots used public workers, seed 330009 and scalar references. All six passed both guards and moved 32 bytes. See [first](pilot-first/results.csv) and [second](pilot/results.csv) timings. One seed cannot yield qualification.

## Replay

Run in this directory after supplying the linked objects from the build replay in `../../../.lake/e33/build/KEY/{0,32}.so`. The JSON input is the ordered list of key, task and ref records. It is also embedded under `manifest` in the corresponding raw archive. Select an unused output directory for every fresh run. The caller is rebuilt in `.lake/e33/native/`, so run commands serially.

```sh
work=../../../.lake/e33
python3 controls.py
python3 run.py "$work/pilot.json" "$work/native/public" --pilot
python3 run.py "$work/manifest.json" "$work/native/primary"
python3 run.py "$work/derivatives.json" "$work/native/derivatives" --parallel
python3 run.py "$work/maintenance.json" "$work/native/maintenance" --parallel
for group in primary derivatives maintenance; do python3 audit.py "$work/native/$group"; done
```

To regenerate the CSVs without executing workers, use the original timing archives as input.

```sh
for group in primary derivatives maintenance; do
    out=../../../.lake/e33/native/rescore/$group
    mkdir -p "$out"
    cp "$group/raw.json.gz" "$out/"
    python3 run.py "$out/raw.json.gz" "$out"
    python3 audit.py "$out"
    for name in cells costs results seeds identical; do cmp "$group/$name.csv" "$out/$name.csv"; done
done
out=../../../.lake/e33/native/rescore
python3 combine.py "$out"
cmp results.csv "$out/results.csv"
cmp edited.csv "$out/edited.csv"
```

Each raw timing block records the key order used for numerical indices, worker addresses and aligned arrays of order indices and batch times in ns. Per-seed times divide each batch by its call count. Within-round ratios precede medians. The raw test records contain the symbols, SHA-256, exit status, stderr, calls, changed stack depth and timing for each placement. Negative statuses are signals. In each costs.csv, check costs include dynamic symbol inspection and process launch. Batch seconds include rejected rounds and exclude warmup. Shared loading, caller compilation and per-process CPU times remain in the raw archive.

## Scheduling change

Base guard checks took over 92 s, including four ten-second timeouts. To reduce elapsed time for the later cohorts, we ran guards in a pool of four processes, each key assigned by manifest index within task modulo four to CPU 0, 1, 2 or 3. Queueing means different processes can briefly share an assigned CPU. We preserved every check, seed, worker executable and timeout. We closed the pool before launching that task's timing on CPU 7. Parallel guard wall time is recorded by task and includes pool setup and teardown. Per-key check seconds overlap and cannot be added for elapsed time. Reversing [parallel.patch](parallel.patch) restores the pilot and primary version of run.py without the option, as checked in audit.py. For the first pilot then reverse the earlier revision patch as well. No scored workers were replaced or admitted after a timeout.
