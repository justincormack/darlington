# Fixed compaction workers and the limits of proof transfer

[Protocol](protocol.md) · [Worker identities](data/manifest.json) · [Lean study](../proofs/report.md) · [Independent transfer registration](extra.md)

**The table theorem travelled farther than the code checker.** We proved the row relation for both encodings, then reused it for tables in nine independent discoveries in three languages. The checker written for the original packed loop recognised none of their loop shapes. Reusing the row result leaves work to establish how a worker computes and uses the row.

## What is connected

The [eight sources](fixed.py) give three scalar controls, a packed AVX2 worker, three independent changes to that worker and an even scalar reference. We froze the source and both links before measurement. The c0 conditional store, c1 unconditional store and four-way assembly use the original local operations. For packed we rebuilt Experiment 28 compact-C2 at 80 s with ordinary rustc O3. The caller supplies disjoint buffers with n valid slots, natural element alignment and n ≤ 131,072. Strict must avoid even transient writes beyond the final count.

1. **Mathematical step.** The [fixed specification](../proofs/models/Spec.lean) commits an ordered prefix, advances by its length, combines sums modulo 2⁶⁴ and bounds writable extent by capacity. The [proof bindings](../proofs/data/audit/bindings.csv) identify matching claims and builds across routes. Assume a correct entering prefix and enough remaining input and output. Strict writes exactly the number retained.
2. **Actual table.** [bridge.py](bridge.py) takes the cold E1 proof after delivery and appends [one transfer lemma](Transfer.lean). It reads linked constants at the checked addresses into Lean lists, using eight bytes or eight little-endian 32-bit words per mask. Lean checks all 16 rows for each of eight links. Low three index bits must select the two halves of each retained word in order. The resulting Step works for arbitrary predicates and either store policy. The [clean check](data/lean.json) reported only propext and Classical.choice. Changing a used index invalidated the table proposition.
3. **Concrete block.** [blocks.py](blocks.py) decodes ELF work bytes with Capstone. For scalar loops it follows all 16 low-bit patterns, tracking word identities, writes, cursor offsets and formal sum terms for four words. For packed it tracks the four successive input vectors. Shifting left by 63 and taking sign bits gives a mask, complemented on the even path. It follows register definitions through each index address, byte expansion or dword load, vpermd, store, popcount and cursor advance. Each group contributes once to the modular vector sum. Strict compares broadcast count with lanes 0–3 and uses a masked store. [Records](data/checks.json.gz) include extracted bytes, rows, paths and linked identities.
4. **Boundary.** The Python rules trust the instruction interpretations, ELF mapping, decoder, documented register roles, valid control flow into the block and non-aliasing. They cover the observed operations. There is no proof of the checker. Loop setup, repetition, horizontal reduction and scalar tails still rely on inspection and tests. A hash binds evidence to a build without establishing semantic correspondence.

## What broke

Every frozen link passed the Experiment 27 ABI and output tests. Both guarded stacks (4,096 and 4,080 available bytes before the call) passed with separately linked copies of the same worker object. The [protected suffix](suffix.c) placed the first unused word on a readable, write-protected page and varied lengths 0–48 and all repeated four-bit patterns. Conditional scalar, assembly, even scalar and strict passed. Unconditional scalar and the three full-vector-store variants faulted at both placements. Those writes are legal under the original contract.

The [14 controls](data/faults.json.gz) distinguish a bad fact from unsupported code. Stale worker or placement, insufficient capacity, the old store for the new contract and a used-lane mutation were rejected. Changing an ignored lane passed. Perturbing shift, widening, permutation input, cursor or sum failed the templates. A compiled mask swap retained the correct table but used an unsupported register sequence. The checker withheld acceptance and the oracle demonstrated the error. A compiled bad scalar tail **passed** the vector check and failed the oracle.

## Performance

Whole calls on 32,768 plus seed modulo 31 inputs. The mix gives equal log weight to the four classes and both placements. Worst is the largest of eight paired class medians against conditional Rust with the same predicate. Entry padding moved every worker 32 bytes modulo 64. [Class measurements](data/classes.csv) · [Summary](data/summary.csv) · [Raw timings](data/times.json.gz)

| Implementation | Text bytes | Mix µs | Worst ratio | Every class ≤1.05 |
| --- | ---: | ---: | ---: | --- |
| Conditional scalar | 258 | 10.73 | 1.000 | Yes |
| Unconditional scalar | 252 | 11.84 | 1.854 | No |
| Unrolled assembly | 158 | 13.44 | 1.709 | No |
| Packed, byte indices | 526 | 4.78 | 0.727 | Yes |
| Packed, dword indices | 558 | 4.73 | 0.724 | Yes |
| Conditional scalar, even | 258 | 10.79 | 1.000 | Yes |
| Packed, even | 558 | 5.16 | 0.783 | Yes |
| Strict masked stores | 606 | 14.32 | 2.219 | No |

The dword table uses 512 bytes against 128. Its paired mix was 0.995× the byte version. No class established a material win in either direction. Even used the same ordering argument and changed both the mask and selected summands. It beat the even reference across all classes. Odd and even are different requests.

Strict cost 2.994× packed on the same inputs. Packed is ineligible under that contract. Against the compliant scalar, strict was faster on mixed data (0.45–0.48×), slower on sparse, dense and runs. Retain the conditional scalar for the all-class objective. No verdict changed by placement and no sibling activity registered at scheduler tick resolution in the 144 processes.

## How far did the checker travel?

After the main comparison [external.py](external.py) took the first public success in each of nine earlier compaction discovery sessions. All nine passed a separate caller check. The unchanged 29 vector checker could not locate its indexed loop entry in any. That is nine unknowns. Each had at least one recognisable addressed table. Lean rechecked all 12 references (nine unique binary/address pairs) using the unchanged transfer argument. The three hand-IR links each referenced a table twice. [Extra data](data/external.json.gz)

An [AD1 adaptation](assembly.py) recognised 65 linked instructions through horizontal reduction. The pointer advances directly and a blend selects the summands. It checks the dword stride and alignment, the row address already associated with the checked data, consumption in the four permutes, output advances and sum. Changing the bit shift from 63 to 62 failed the template. This additional pattern is specific to AD1. It brings the diagnostic coverage to one of nine. It leaves the original misses intact.

## Effort and reproduction

One coordinator started at 14:18:51 UTC on 26 December 2026. The first frozen manifest was committed at 14:22:38, linked checks at 14:30:15 and primary timings finished by 14:30:52. These roughly 12 minutes include coordination, pilot, authoring, tool calls and repairs. The external probe and one additional template took about another two minutes including the rebuild audit. The pre-existing 27/28 harness and the measured E1 proof are dependencies. Charge E1 in the proof study.

Summed subprocess or operation wall time included 2.30 s for the recorded builds, 29 ms extracting the 16 links, 9 ms checking the blocks, 4.80 s for supplementary builds and native checks, 0.79 s for the batched positive Lean replay and 4.31 s for timing processes. The external builds and oracle checks took 1.82 s, Lean 0.96 s. These totals exclude some repeated builds, failed commands, investigation and reporting. An initial negative-test wrapper incorrectly required clean axioms even on the deliberately rejected file. It now checks for the expected failed proposition and enforces the axiom policy on success. The first external build call supplied a session label instead of the required language key and was corrected before any comparisons.

Use the pinned 28 host tools, Python 3.13 with assertions, Capstone 5.0.7, pyelftools 0.32, the repository Lean and rustc 1.99.1. From this directory, `python3 audit.py` checks the archives. `python3 audit.py build` also rebuilds all 16 main links in fresh scratch and checks both positive Lean inputs. `python3 assembly.py` checks the adaptation and its shift control. `python3 timing.py` regenerates both tables.

To recollect on the matching topology (CPU 4 and sibling 12), use a separate checkout with the proof archives and run the following commands. They replace the measurements. The protected-page controls intentionally fault in child processes.

```sh
set -e
ulimit -c 0
python3 fixed.py
python3 pilot.py
python3 verify.py
python3 bridge.py
python3 faults.py
python3 timing.py collect
python3 external.py
python3 assembly.py
python3 audit.py build
```

### Additional check on the open search

After selection, [reserve_rows.py](reserve_rows.py) took every distinct packed binary in the [search probe](../search/data/transfer.json.gz). It used the archived disassembly and constants to find an unambiguous candidate address referenced by LEA, using width from the probe and checking the four singleton masks. [All 46 bindings](data/reserve_rows.csv) reduced to two distinct byte strings, one byte-indexed table in 28 links and one dword table in 18. Lean decided Valid over all masks once per distinct table and instantiated the unchanged E1 transfer theorem for each. Both passed. The clean Lean invocation took 0.49 s. The first log reader rejected wrapped lines in Lean's axiom report. Normalising whitespace fixed the reader.

Run `python3 reserve_rows.py` to regenerate the bindings and check the two specialisations. The generated Lean source SHA-256 was `abd5c0b8d20c74b7c10773b70e0b402232b93e052595f447053955bfdbbd86b4`. The lookup trusts the archived objdump mapping. None of these checks establishes which row the loop actually selects. The 46 misses on the full local block stand.
