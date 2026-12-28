# Shared functional model for 35.2

[Model.lean](Model.lean) gives common M evidence for both versions of the
[fixed pilot contract](contract.md). The public specification and the
executable model are in the same file. Separate their dependency closures
before preparing any future matched packets.

## Theorems

In namespace `Pilot`, each `Word` is a natural number below `radix = 2^64`.
A `Frame` holds the three metadata words, two triples of limbs and the old
output quadruple. Index zero is least significant. All fields vary freely
subject to `Admissible`, which requires zero padding only if both lengths
are at most three and capacity is at most four. Declared inputs may have
leading zeros. The mathematical `sum` uses only the declared prefixes.

* `adc_exact` accounts for a low word and a one-bit carry in one addition.
  `add_exact` composes three such steps on arbitrary triples. Decoding the
  four provisional words gives the exact natural sum of the full triples.
  `input_padded` relates each full triple to its declared value.
* `normalize_exact` works on every quadruple. The returned length `n` is at
  most four and the prefix still decodes to the full value `v`. For every
  natural `k`, `n ≤ k` iff `v < radix ^ k`. Taking `k = 0` gives length zero
  exactly for zero. Taking `k = cap` gives the capacity test.
* `copy_exact` proves pointwise selection from the provisional prefix and
  old suffix, and preservation of the prefix value.
* `run_correct (f : Frame) (h : Admissible f) : Spec f (run f)` composes the
  helpers. Invalid metadata returns 255 with the original frame regardless
  of input digits. Valid metadata with sum at least `radix ^ cap` returns
  254 with the original frame. Otherwise the natural status is the shortest
  length, fits capacity, and decoding that prefix gives the exact sum.
  All metadata, input limbs and output suffix words are preserved.

The model is total by Lean's ordinary definition checks. Its fixed three
addition steps handle variable logical lengths through padding. This leaves
variable-trip loops outside the proof. Frame equality describes final values
only. Access traces, physical memory and alias bounds, the status in RAX,
stack, ABI, native return, and any translation or linked-byte correspondence
require independent evidence. The model alone gives no S or B credit.

## Recheck and execute

Run from the repository root with the pinned stock Lean 4.37.1
(`6be762c4573d467cf3159beda61a8e74cc269a36`). The sole import is `Std`.

```sh
cd experiments/35-verified-low-level-evolution/pilot
lean --version
/usr/bin/time -f '%e %U %S' lean -DwarningAsError=true Model.lean
```

The file prints transitive axioms. The composed proof and the two arithmetic
proofs and normalization use `propext`, `Classical.choice` and `Quot.sound`.
The copy proof uses only `propext`. No added axioms or proof holes are used.
The usual Lean kernel, its imported environment and this interpretation of
the API are trusted.

This optional smoke check adds one to three maximal limbs. It exercises an
exact fit, a short buffer and invalid metadata with zero capacity.

```sh
lean -DwarningAsError=true --stdin <<LEAN
$(cat Model.lean)
open Pilot
local instance : NeZero radix := ⟨by decide⟩
def sample (b cap : Word) : Nat × List Nat :=
  let f : Frame := ⟨3, b, cap, fun _ => ⟨2^64-1, by decide⟩,
    fun i => if i.val = 0 then 1 else 0, fun _ => 42⟩
  let r := run f
  (r.1, List.ofFn fun i => (r.2.out i).val)
#eval [sample 1 4, sample 1 3, sample 4 0]
LEAN
```

Observed `[(4, [0, 0, 0, 1]), (254, [42, 42, 42, 42]), (255, [42, 42, 42, 42])]`.

## Effort and repairs

Charge about three shared agent-minutes on 28 December 2026, from roughly
11:54:30 to 11:57:30 UTC including documentation and replay.
The first complete theorem checked at 11:56:22, followed by warning cleanup
at 11:56:27. Two fresh Lean processes rechecking the file with warm imports
measured 0.41/0.50/0.13 and 0.41/0.51/0.12 seconds (wall/user/system).
The successful smoke run including rechecking measured 0.43/0.56/0.11.
No clean dependency rebuild, incremental editor check, token count or
price was measured.

Initial stock Lean attempts rejected vector literal notation and
`split_ifs`. Explicit index matching and grouped `repeat' split` worked.
Normalization initially left conditionals on concrete finite indices
opaque to `omega`. Enabling decision of closed propositions in `simp`
resolved them. Deprecated conditional lemmas were replaced. The smoke
example initially lacked numeral instances for `Word`, resolved locally
with a proof that the radix is nonzero. These were construction issues.
No change to the contract was required.
