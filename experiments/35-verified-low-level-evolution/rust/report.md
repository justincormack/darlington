# A1 · Rust through rustc MIR

## 35.1 · Route and smoke check

On 28 December 2026 this host had neither Charon nor Aeneas installed.
The GitHub releases/latest API request timed out after 10 s. Git HEAD
lookup and fetching the individual pin files succeeded. At
[Aeneas f06cd91](https://github.com/AeneasVerif/aeneas/tree/f06cd91e15348b9f52dd41a932ba96f5c3cfbb95)
the [backend](https://github.com/AeneasVerif/aeneas/blob/f06cd91e15348b9f52dd41a932ba96f5c3cfbb95/backends/lean/lean-toolchain)
uses Lean 4.38.0-rc2. Its [Charon pin](https://github.com/AeneasVerif/aeneas/blob/f06cd91e15348b9f52dd41a932ba96f5c3cfbb95/charon-pin)
[bea3fcc](https://github.com/AeneasVerif/charon/blob/bea3fcc27f625ee05ffe2a1acd1d761e8d2f32b9/charon/rust-toolchain)
requires nightly-2026-11-25 and rustc-dev among other components. The installed
nightly was 3e92e1a2d (2026-11-01) and only Lean 4.37.1 was installed.
Under the time and dependency budget I did not build those tools.
The attempted lookup at charon/rust-toolchain.toml gave HTTP 404, resolved
by using charon/rust-toolchain. This is a setup decision, with no evidence
about Aeneas coverage.

The fallback accepts explicitly trusted translation. From this directory
run `./smoke.sh /tmp/exp35-smoke`. Rust 1.99.1 (58cf8f9c3, LLVM 23.1.1)
emits optimised MIR together with an object. Python 3.13.5 translates the
single block of [carry.mir](evidence/carry.mir) to Lean 4.37.1 (6be762c45)
and compares it to [Carry.lean](Carry.lean). `Smoke35.exact_adc` proves
for every pair of 64-bit operands and Boolean carry that the returned
low word plus 2^64 times the outgoing bit is the exact sum. Checked
axioms, input identities and warm wall and CPU times are in [smoke.log](smoke.log).
The first check also took 0.27 s wall, 0.19 user, 0.10 system. Formatting
via rustfmt was unavailable on the pin, so the final fixture was formatted
by hand. No new dependency builds.

This proves arithmetic for the translation. Trust rustc parsing, type and
borrow checking, MIR optimisation and printing, this narrow reader and
its operator definitions. Storage lifetime markers and debug information
are erased. The human-readable MIR format is unstable. The smoke translator
only handles this straight-line subset and makes no claim about Rust in
general. Object production, LLVM, linking, the C boundary and execution
remain trusted for any extrapolation to native behaviour. Proceed to the
pilot with a separate restricted MIR reader for its actual operations.

## 35.2 · Two Rust builds and source proofs

Run the following here after the pilot build. The checks work independently
of linking, and compare the generated objects, compiler configurations and
MIR with the native build when `../pilot/rust-build` exists.

```sh
./verify.sh
python3 mutations.py
```

[build.sh](build.sh) builds [pilot.rs](pilot.rs) with pinned rustc,
edition 2021, no_std, lib, x86_64-unknown-linux-gnu, -O and panic=abort.
The edit adds only `--cfg edited`. See [base](evidence/base.cfg),
[edited](evidence/edited.cfg), [source](evidence/source.sha256) and
[object and MIR hashes](evidence/build.sha256). No Cargo features, imports,
external dependencies, unsafe blocks, foreign calls or raw pointer operations.
The externally named C ABI entry takes a Rust mutable reference requiring
the whole aligned, initialized, exclusively borrowed 13-word frame.
The symbol export has a lint exemption for no_mangle. The remaining code
denies unsafe_code. The caller must meet the reference preconditions and
ensure symbol uniqueness. No extra conversion wrapper.

Addition always consumes all three physical words per input, with logical
lengths and padding handled as in the [frozen contract](../pilot/contract.md).
The compiler inlined overflowing_add to AddWithOverflow. The only edited
routine computes the length as the sum of nonzero suffix indicators,
replacing an early-return chain. Both helpers are deliberately non-inlined
in both builds. No other source or optimization concession was needed for
the extractor. This pilot does not test a variable-trip carry loop.
In the observed objects sum35 calls add35 with its stack result pointer
in RDI and frame in RSI, then len35 with the result pointer in RDI and
length returned in RAX. The edited length uses OR and SBB. These are
observations of the Rust ABI on this build.

### Checked statements

[extract.py](extract.py) translates each optimized MIR dump from the same
rustc invocation as the object. It unfolds acyclic branch paths, preserves
the two pure calls and collects output stores in order. The only loads
after a store in the accepted pilot paths are from the immutable local
sum. Reference copies are represented by values. [RustOps.lean](RustOps.lean)
defines 64-bit primitives, a write trace with indices in Fin 4 and its
application. [Extracted.lean](Extracted.lean) is regenerated and compared
byte-for-byte before checking [Proof.lean](Proof.lean).

| Statement in Rust35 | Scope |
| --- | --- |
| base_add, edited_add | Every frame, all four provisional digits equal Pilot.add. The low and step proofs account for both overflow flags. |
| base_len, edited_len | Every four-word array, including arrays outside the addition image, returns Pilot.normalize. |
| base_refines, edited_refines | Every frame gives exactly Pilot.run. The sequence of output indices is precisely 0 through n−1 in order on success and empty on either error. |
| same_trace | Both entries have the same status and ordered writes including values. |
| base_correct, edited_correct | For every Pilot.Admissible frame the materialized result satisfies Pilot.Spec via Pilot.run_correct. |

The checked definitions terminate structurally, with all paths expanded
and all indices static. This covers the translated routines' arithmetic,
representation, errors, logical frame, bounds, ordered writes and return.
[Replay](evidence/verify.log) lists dependencies on at most propext,
Classical.choice and Quot.sound. The edited add proof is reused by
definitional equality. A new length proof splits the 16 zero patterns.
Trace equality then reuses the base caller proof. Both variants were
designed and checked together. This gives no isolated measurement of
maintenance effort or prospective repair predictability.

### Assurance limits

Classify the implementation connection as mechanically checked under
named trust in rustc through optimized MIR, the printer, the Python
reader and its interpretation of operations and frame layout. This is
a small trusted translation for these pinned inputs. It skips declarations,
debug scopes and storage markers and relies on valid, well-typed MIR,
including correct borrow and lifetime information, Copy values, no
unwind and the observed absence of aliases to mutable stores. It does
not support general loops, dynamic indices, panic paths, unsafe pointers,
foreign calls or arbitrary intrinsics. The proof makes no physical ABI,
stack-size, loader, address, runtime or byte claim. Execution still depends
on LLVM, assembler, linker, ABI, host and harness. A1 supplies M and
conditional S. See the separate native and A2 records for T and B.

### Controls and costs

[Predictions](mutations.md) preceded [mutations.py](mutations.py).
Each source fault produced new MIR, Lean and object hashes. All three
translations compiled and the original proof failed at the predicted
theorem. For constant length the proof first failed while unfolding
an absent operation. Independently, Lean proved admissibility and a
concrete discrepancy against Pilot.run in each case. In [order](evidence/mutations.log)
the faulty and expected lengths were 0 and 4 for a dropped carry, the
first output words were 0 and 1 for a shifted store, and the lengths
were 4 and 0 for an empty sum with normalization omitted. An unchanged
rebuild passed. Binary-only changes cannot be detected at this boundary.

UTC effort on 28 December, approximate wall-time charges including waits.
Token and price data unavailable. Parallel workers are separate.

| Interval | Work |
| --- | --- |
| 11:53:10–11:54:25 | Inspect host, dependency pins and alternative MIR route |
| 11:54:25–11:54:50 | Smoke translation and theorem |
| 11:54:50–11:55:21 | Shared implementation, build and inspection for A1 and A2 |
| 11:55:21–11:56:21 | Smoke replay, registration of evidence, model coordination |
| 11:56:21–11:57:26 | Pilot translator, operation definitions, compile and repair |
| 11:57:26–11:58:21 | Both proof variants including repairs |
| 11:58:21–11:59:39 | Identity replay and fault controls |
| 11:59:39–12:00:30 | Documentation and final checks, rounded up |

First two-variant compile with cfg queries took 0.17 s wall, 0.05 user
and 0.09 system. Clean replay took 0.13 s for that build, 0.01 s to
translate, 0.42 s for the shared model, 0.19 s for operations, 0.24 s
for extraction output and 0.43 s for both proofs. Rechecking the proof
with dependencies built took 0.45 s. These times do not flush OS caches.
CPU breakdown appears in the replay. An initial mutation run took 4.95 s
wall, 5.09 user and 1.99 system. Adding the admissibility witnesses and
rerunning took 5.00 s wall. Other command CPU was not collected.

Development failures were localized. RustOps required a proved NeZero
instance for the shared radix. The initial add proof needed an explicit
Boolean conversion lemma for the top limb, and length goals required
reducing Fin numerals. The next caller attempt left run hidden inside
Refines. Unfolding it exposed five remaining output-function equalities,
closed by enumerating Fin 4. No admitted facts, weakened contract or
changes to the frozen Rust code were used to repair these checks.
