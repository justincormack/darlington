# Shared functional proof for 35.4 and 35.5

[Library.lean](Library.lean) is independent of both native implementations.
Namespace `Library35` models the [API](api.md) with `B = 2^64`, `M = B²` and
two unconstrained `Fin B` fields per input. The low field comes first and
`val` gives the natural value below M. The proof covers every bit pattern.

## What checks

* `len_spec` proves minimal length. For every natural k the length is at
  most k exactly when the value is below Bᵏ. This includes zero and both
  limb boundaries. `cmp_spec` relates high-first lexicographic comparison
  to numeric order with codes 0, 1 and 2.
* `add_spec` propagates a single low-word carry (`carry_bit`).
  `sub_spec` borrows on low-word underflow and computes
  `(M + val a - val b) % M`. The added modulus prevents truncation by
  natural subtraction. Both operations discard overflow above two limbs.
* `mul_spec` expands the product. The high-high term is a multiple of M.
  The low-low product supplies the low result and one high word
  (`product_high_fits`). Each cross product contributes only its low half
  to the high result, with each high-word addition allowed to wrap.
* `madd_spec` composes multiplication and addition. `horner` proves by
  induction that a fold with any bounded decoder and a correct modular
  multiply-add step agrees with an independent natural sum by powers,
  reduced once at the end. `horner_zero` starts at zero, including the
  empty list. `poly_spec` seeds the accumulator with a and applies two
  steps for b and c, yielding `(a*x^2 + b*x + c) % M`. Zero x, zero
  coefficients and leading zeros need no exceptions. The native API only
  has the three-coefficient case. Intermediates always fit after reduction.
* `High.step_spec` and `polyHigh_eq` check the high-first intermediate
  representation obtained by exchanging fields and converting at arithmetic
  boundaries. The conversions cancel by definition. These lemmas establish
  the logical conversion only. A native layout change still needs evidence
  of which fields are actually loaded and stored.
* `finish_spec` checks the adapter on arbitrary old output and result.
  Capacity above two returns 255 with the old output. At valid capacity k
  a reduced result at least Bᵏ returns 254 with the old output. Otherwise
  the returned length is canonical and fits, its prefix decodes to the
  result and the old suffix survives. In particular zero succeeds at
  capacity zero. `client_spec` composes this policy with the polynomial.
  `addInto_spec` uses the same policy for addition and `alias_spec`
  takes the original first operand as the old output.

This is M evidence. Snapshots describe final values. They cannot show that
a native error path performs no stores, that reads precede overlapping
writes, or that a partial overlap is safe. Addresses, instruction traces,
stack and ABI discipline, termination of machine code and correspondence
to any source, object or linked artifact remain separate obligations.
Preparing these evolution lemmas up front counts once as shared work.

## Replay and cost

From the repository root with stock Lean 4.37.1 and its `Std` import run

```sh
cd experiments/35-verified-low-level-evolution/library
/usr/bin/time -f '%e %U %S' lean -DwarningAsError=true Library.lean
```

The printed axiom dependencies are contained in `propext`,
`Classical.choice` and `Quot.sound`. No added axioms or proof holes.
Two warm replays in fresh processes took 0.58/0.92/0.11 and
0.59/0.94/0.12 seconds (wall/user/system). An additional smoke run in
0.60/0.92/0.12 seconds including checking used

```sh
lean -DwarningAsError=true --stdin <<LEAN
$(cat Library.lean)
open Library35
def sample (cap : Nat) : Nat × Nat × Nat :=
  let a : V := ⟨word (B - 1), word (B - 1)⟩
  let b : V := ⟨word 2, word 0⟩
  let r := addInto cap a a b
  (r.1, r.2.lo.val, r.2.hi.val)
#eval [0,1,2,3].map sample
LEAN
```

Adding two to M−1 in place returned statuses 254, 1, 1 and 255.
The old high limb survived all four calls and only the successful calls
changed the low limb to one.

Charge about 3½ shared agent-minutes on 28 December 2026, approximately
12:05:00–12:08:30 UTC including review, construction, repairs, replay and
documentation. Lean rejected the reserved name `prefix` and a deprecated
conditional lemma under warnings-as-errors. Using `readPrefix` and
`ite_eq_right` resolved both. No API changes or toolchain builds.
