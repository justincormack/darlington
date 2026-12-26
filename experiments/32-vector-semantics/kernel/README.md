# V1 · Conditional AVX2 expression certificates

Run from the repository root with Lean 4.37.1, Python 3, Capstone 5.0.7 and pyelftools 0.32.

```sh
K=experiments/32-vector-semantics/kernel
D=.lake/e32/kernel
mkdir -p "$D"
python3 "$K/check.py" .lake/e31/R1/0.so --emit "$D/R1.json" --lean "$D/R1.lean"
python3 "$K/check.py" .lake/e31/R1/0.so --replay "$D/R1.json"
python3 "$K/controls.py"
```

Default symbol is worker. Supply --symbol work to change it. --start 0x60 designates the header relative to the symbol. Automatic selection takes the first backward branch enclosing VPSADBW. --scan switches to complete words without adjacent XOR or carry. Each invocation rebuilds the model and runs a fresh Lean process on the generated proof. Each has a 60 second timeout. Timings are elapsed seconds. Failures mean unresolved.

## Claim and checks

Inspect the generated Lean file for exact premises and conclusions. For arbitrary qwords x and arbitrary initial register file r, start replaces the designated header constants and, in pairs mode, the high qword of the carry with x 0. Word x j means input at i+j. The lowest load address must be x 1 in pairs mode or x 0 in scan mode. The caller must establish this, valid readable contiguous memory, no wrapping, and the header bindings. Code lists the physical vector register operations in order. In each lane theorem, run folds step over that list. Lean checks the proposed unsimplified expression by definitional equality, then rewrites it to nested modular qword adds of incoming lanes and per-word counts. Further equations check unchanged constants and the outgoing boundary word in the carry.

Pop32 models little-endian bytes, the whole 16-bit shift, separate 128-bit shuffle tables with high-bit zeroing, byte wrapping, unsigned absolute differences and qword wrapping. The byte theorems use bv_decide. pcCorrect links the result to true-bit count over the eight bytes. The proof uses ordinary kernel reduction, including decide +kernel. The bit list and Group32.W, and the collection of lane equations and Group32.Counts, have no mechanised bridge here.

produce proposes a derivation. Replay skips it. Trusted image and render code decode, specialise supported immediates, recover memory offsets and constant candidates, check syntax and associate leaves with theorem statements. Adjacent XOR accepts either operand order. Coverage and incoming permutation checks run in Python and as separate concrete Lean theorems on the extracted indices. Their extraction from the target equations remains trusted. A certificate binds the full file including relocation bytes, symbol, region, contract, model, checker and tool versions. Trust also includes ELF mapping, absence of loader changes to relevant bytes, Capstone, instruction definitions, Python execution, Lean installation and kernel. No external SMT oracle.

Scalar operations are outside the projected trace. Preheader constant detection is linear and conditional. Actual reachability, table loads and alignment, memory safety, header establishment, effective scalar addresses, progress, flags, cleanup consumers, tails and ABI all remain open. This is expression credit only. Unsupported modes include fused memory XOR, other shift counts, delayed byte accumulation and other population count algorithms.

## Public pilot ledger

Elapsed author checkpoints on 2026-12-26 UTC, rounded. One session, active time approximated by elapsed intervals including short foreground tool waits. CPU and inference use were not separately metered. Never add the overlapping process timings in public.jsonl to these totals.

| End UTC | Cumulative s | Work |
|---|---:|---|
| 16:52:12 | 66 | Read plan and public cases, design model |
| 16:53:16 | 130 | Universal byte composition and repairs for shift width and local definitions |
| 16:53:39 | 153 | Register semantics and packing |
| 16:54:37 | 211 | ELF projection |
| 16:55:25 | 259 | Producer and replay |
| 16:56:03 | 297 | R1 first success after fixing zero substitution and unused simp warnings |
| 16:56:05 | 299 | R3 first success |
| 16:57:12 | 366 | True-bit theorem, permutation checks and certificate grammar |
| 16:57:41 | 395 | Destination check, public controls and executable freeze |

public.jsonl records the frozen rerun. The invalid lane proof reverses one destination's lanes while preserving coverage, so physical equality must fail. Fresh and unchanged runs include mandatory model rebuilds.

Controls and documentation completed by 16:58:40 UTC, 454 s cumulative. All seven negative challenges failed to obtain a receipt. The reversed lanes reached Lean and failed the change tactic after 18.31 s. No independent review is included in this author ledger.
