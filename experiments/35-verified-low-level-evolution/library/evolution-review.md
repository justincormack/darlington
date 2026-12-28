# Independent review of the incremental library

**Verdict.** The exact builds reviewed pass the reduced contracts under the [baseline assumptions](review.md), with the two specific pointer cases in [alias.md](alias.md). The solver-to-Lean connection remains a reviewed manual argument. I found no incorrect return, unauthorised access or missing exit in these implementations. This review covers IDs 0–9 in [evolution](bench/evolution.json) and ID 8 in [search](bench/search.json), both placements. I did not rerun performance measurements.

## Replay and identity

I matched the harness, source, object and 22 ELF hashes, checked symbol locations in file-backed read/execute segments and found no dynamic relocations into the bodies. Worker bytes agree between placements. The client differs only in the displacement of its direct call, which resolves to each corresponding `poly`. The reserve symbol list omits `add_into`. I checked that symbol directly in each ELF against [the recorded checks](evidence/evolution.jsonl).

```sh
p=../../../.lake/e35env/bin/python
"$p" -B check.py bench/build/evolution/{0..9}/bench{0,32}
"$p" -B check.py --expanded bench/build/search/8/bench{0,32}
```

All 340 evolution paths and 24 expanded paths passed. These replays took 13.81 and 1.24 seconds wall, 13.83 and 1.24 CPU. Checker SHA-256 was `870722ed5820516e45ca71d7c586cb93b9edd2224b8ed1f80d7a8d586ccd5a5e`. I also tried `--whole` for the affected arithmetic symbols. All evolution checks passed, with Rust multiply-add as high as 1,477 ms. Both expanded polynomial checks timed out at 1,504 ms in that mode. This diagnostic took 20.13 seconds wall. The default carry encoding avoids those timeouts.

## Arithmetic and layout

I checked [Expanded.lean](Expanded.lean) with the compiled Library import and again with both sources joined in memory under Lean 4.37.1 with warnings as errors. The reported axioms stay within the baseline set. The new low-word overflow test in `plus` implements the quotient used by `vadd`. I separately checked the following in namespace Library35 using the same source replay.

```lean
theorem reviewCarry (x y : Word) :
    (if (x.val+y.val) % B < x.val then 1 else 0) = (x.val+y.val)/B := by
  unfold B
  split <;> omega
```

With each high sum reduced to 64 bits, this gives the modular addition in `add_spec`. The Python encoding and the ISA semantics still require trust. On [search 8](B/continuous/one.S), the two cross terms of the square are equal by commutativity. Sharing one fresh low word in `cut(x,x)` matches the doubled IMUL result. The low-low MUL contributes both halves. R11:R10 holds the square while the original x is used for b*x+c. The last stage multiplies the square by a and adds that independent sum. Product substitutions can be instantiated in this order after operand checks. No multiply flags are consumed. The checked expression agrees with `expanded`, whose value equality suffices because the two-word radix representation is unique. This is a separate proof for the expanded algorithm. The ordinary Horner checker rejects that link.

For evolution 2–9 each `vmadd` consumes three consecutive pairs, uses two truncated cross products and one wide product, then adds offsets 32 and 40 with ADD/ADC. The helper in Rust and macro in assembly are inlined. The public polynomial retains its baseline body except for ID 5. IDs 2 and 4 have identical ELFs despite the explicit Rust high-first struct. ID 5 adds six moves using R10. After three moves RAX holds the high word and RDX the low, then the next three restore the original order. This tests a reversible conversion only. Lean's `High.roundtrip` proves value preservation, while disassembly establishes the physical change.

## Exact alias and disjoint output

| Evolution ID | add_into addresses | Bytes | Paths per pointer case |
|---|---|---:|---:|
| 6 and 8, Rust | 0x402000 / 0x402020 | 88 | 5 |
| 7, assembly | 0x402120 / 0x402140 | 74 | 6 |
| 9, assembly | 0x402120 / 0x402140 | 76 | 5 |

Both Rust variants use raw pointers and snapshot the operands before writing. ID 6 spells p as `*const V` where the packet uses `V *`. The SysV pointer ABI agrees and stores use the writable output pointer. Both require valid aligned storage and access permissions without conflicting borrows or races. The Rust replica produced identical ELFs. Assembly 7 branches on the high ADC result while 9 constructs the length with conditional moves.

Each leaf reads all four input words before any output store on valid requests. The checked sum uses entry values. In place, RSI and RDI share the same symbolic base and backing bytes. For disjoint calls the frames are separate by assumption. Capacity above two returns 255 first. Insufficient capacity returns 254. Neither error nor a zero sum writes any buffer. Each success writes only the live prefix, preserving the unused suffix and second operand. This supplies the store evidence beyond `addInto_spec` and `alias_spec`. Partial overlap remains outside the contract.

I matched each existing worker.so routine byte-for-byte to both ELF placements and independently tested 23,040 calls per variant. Seed 350421 selected 256 first operands and random sentinels. I chose second operands to force sums of zero, one, 2⁶⁴−1, 2⁶⁴, 2¹²⁸−1 and a random value. Capacities were 0, 1, 2, 3 and UINT64_MAX, with output immediately before, at or immediately after the input array. All statuses and full buffer snapshots matched.

Independent review and reporting took 131.0 agent-seconds on 28 December 2026, 12:19:01.890809 to 12:21:12.934557 UTC.
