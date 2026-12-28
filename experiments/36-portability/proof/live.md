# Active span supplement

[Live.lean](Live.lean) covers the algorithm in [A's Rust fold](../workers/A/active/fold.rs) and [D's AMD64](../workers/D/active/x86.S) and [AArch64](../workers/D/active/arm.S) folds. The starting scratch prefix may contain up to 4,096 words, including high zeros. Its tail is arbitrary. Each of up to 4,096 additional inputs has at most 4,096 words.

- `add_correct` skips empty inputs and models zero extension to the larger span before calling the [model worker](Model.lean) in place. A nonzero carry equals one and implies the pre-append span is below 4,097. The separate `extend_mask` lemma checks the Rust increment mask on the extension loop's range.
- `fold_correct` maintains the exact sum, a nondecreasing span bounded by 4,097 and unchanged words from the resulting span onward. `from_live` counts the initial prefix as one more summand to discharge the bound for the entire fold.
- The folds return the trimmed length. `publish_correct` models the caller's capacity check and delayed commit. On success the minimal prefix gives the sum and every old destination keeps its suffix. Overflow gives `tooSmall` and an empty destination patch. The scratch patch describes the final 4,097-word view, including any unchanged tail.

This assumes validated buffers and the mathematical worker semantics. It does not establish the guards, memory access traces, emitted instructions, ABI or resource bounds of either implementation.

## Replay from this directory

```sh
set -eu
lean --version
sha256sum Model.lean Live.lean
/usr/bin/time -f '%e elapsed %U user %S system' lean -DwarningAsError=true -o Model.olean Model.lean
/usr/bin/time -f '%e elapsed %U user %S system' env LEAN_PATH=. lean -DwarningAsError=true Live.lean
rm Model.olean
```

On 2026-12-28 at 13:34:41–13:34:42 UTC, Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36) exited 0 on both files. Times in seconds were 0.55/0.87/0.12 and 0.26/0.23/0.11 respectively (elapsed/user/system).

```text
338bb873a9b7ff1efd8b53e3f55be61a8719a038e5bbc31fd05f6b7e9b810a0c  Model.lean
bac133607cb98d63b17c0618bb013b32d9384f559e27d0f1ba2f41ed354f8513  Live.lean
'ExactSum.Live.extend_mask' depends on axioms: [propext, Classical.choice, Quot.sound]
'ExactSum.Live.from_live' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Separate supplemental charge on 2026-12-28 from 13:33:02 to 13:35:02 UTC (120 agent-seconds), including inspection, development, failed elaborations, replay and notes. Total development CPU was unmetered.
