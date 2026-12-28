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
