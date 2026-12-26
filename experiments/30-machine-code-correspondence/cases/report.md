# Experiment 30 · Executable identity and concrete state checks

**All 68 linked programs reached their nominated region.** On two traced calls per link, every observed live register, committed prefix and modular sum agreed with the [evaluator's mapping](../roles/protocol.md). This checks that the proposed entry premises occur in ordinary calls. It leaves universal correspondence to the static study.

## Coverage and ancestry

The [manifest](manifest.json) binds source, author lineage, compile commands, object, guarded probe, original prior binaries, entry addresses and both final link hashes. The inventory uses 24 Rust, three hand LLVM IR and seven assembly workers. The 19 byte-table and 15 dword-table workers include one, two, three, four, six and eight four-word groups per main iteration. The [registered split](../registration.md) groups related loops across authors.

* Two development workers come from the [fixed study](../../29-portable-verification/compact/data/manifest.json). They share the same Experiment 28 submission. The dword variant changes table storage and consumption.
* The [external probe](../../29-portable-verification/compact/data/external.json.gz) supplies the first public success from each of nine Experiment 27 discovery sessions, all attempt zero. We reproduced their original hashes and added a second placement using the identical object and caller.
* The [search archive](../../29-portable-verification/search/data/reserve.json.gz) contains 25 packed recipes at two placements. Grouping by both linked hashes leaves 23 distinct pairs. We rebuilt one recipe per pair, retaining the aliases in the manifest. In particular, d2073d shares both binaries with 5579a2, and fdd5d7 shares both binaries with fc4c52. The two continuations inherit C1. The 18 nominations are the [checked choices](../../29-portable-verification/search/data/curves.csv) at 50 and 105 seconds with preparation already available. Identity matching permits reuse of those original timings.

All 59 previously recorded binaries matched exactly. All 34 pairs changed the work entry residue modulo 64. Every link passed the independent [Experiment 27 caller](../../27-representation-optimisation/driver.c) and ABI probe on seed 3001. Each object also passed the [29 guarded wrapper](../../29-portable-verification/search/study.py) on seed 3000, with 4,096 writable bytes below the pre-call stack pointer. The witness output matched the original Lean-derived examples in all 34. The guarded wrapper is a separate link for the two development and nine external workers. It is identical to the first search placement for search workers. Sampling cannot establish a static stack bound.

## Concrete transitions

[Traces](observations.json.gz) record the first large call of the original executable in GDB. We broke at work, the first three visits to the nominated header, the fall-through after the back edge and the return to the caller. Each trace continued through the caller's normal output validation. We checked the entire committed prefix in memory at all four loop stops and on return, keeping its digest. Input and output register values are byte differences from each buffer's base. Stack values are relative to work entry. Other live registers include table address, counters and each accumulator lane. We checked the actual table bytes through the observed live register against the [Lean bindings](../data/tables.json.gz). The replay independently regenerates the input from the caller seed and compares the states with an ordinary ordered filter and wrapping sum.

Pad 0 used seed 3104 for 32,772 words. Pad 32 used seed 3196 for 32,771. On 9874dd at pad 32 the 12-word body handed off after 32,760 words, with 11 left. Its biased remaining-count register held 2⁶⁴ − 1. The caller ultimately received 16,284 words, including seven from the remainder. This is an instance where checking the live value as an ordinary unsigned length would reject a valid implementation.

A [second probe](zero_full.json.gz) used the same seed 9968 at both pads, chosen to produce 32,785 words and initial masks 0000 then 1111. In all eight four-word links the first iteration committed zero words and the second committed four at the original cursor. Wider bodies presented both groups inside one iteration. All 68 calls had a nonempty remainder. These observations do not reveal every intermediate write or check every edge condition.

## Cost and replay

[Recorded build and caller checks](costs.json) took 11.88 seconds elapsed and 11.99 CPU seconds. Compiling workers took 2.21 seconds, linking both placements took 1.49 and ordinary caller checks took 1.07. Preparing the guarded caller per object took 4.01 seconds and linking and running the probe took 1.11. The two trace collections took 12.84 and 12.86 elapsed seconds, 12.72 and 12.74 CPU. The first script attempted to read a zero-byte output at the initial header. GDB required a positive read size, so the script now handles empty prefixes explicitly.

Common evaluation work ran approximately 14:49–15:00 UTC on 26 December 2026, including assembly inspection, preparation, trial runs, repeat collection with runtime table digests, replays and reporting. The intervals overlap other study work. Recorded timings omit exploratory commands and redundant rechecks. There is no per-route charge for this common corpus.

Use the same Linux x86-64-v3 host tools as Experiment 29, including Python 3.13 with assertions, pyelftools, Capstone, rustc 1.99.1 with LLVM tools, GCC 14.2, binutils 2.44, Lean 4.37.1 and its packaged Clang 23.1.3. New traces require GDB 16.3 with Python and permission to debug a local child. From this directory, rebuild and check the archived data without overwriting it.

```sh
set -e
python3 corpus.py
python3 ../roles/hints.py
python3 traces.py
```

[corpus.py](corpus.py) uses scratch directories and copies only absent links into `.lake/e30/links`. It checks compiler names and flags while allowing different tool installation prefixes. Existing mismatched links stop the run. [traces.py](traces.py) audits the archive by default. `python3 traces.py fresh` invokes [sample.py](sample.py) in GDB and compares all normalised observations. Recollection in a disposable checkout uses `python3 corpus.py record`, `python3 traces.py record` and `python3 traces.py challenge`. Keep the evaluator's loop and table records consistent with the executable identities.
