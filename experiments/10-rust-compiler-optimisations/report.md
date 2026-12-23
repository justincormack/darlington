# Experiment 10 — Reconstructing compiler optimisations in Rust

[Plan](../../experiment-10-rust-compiler-optimisations.md) at b998f40.
The [decisions](NOTES.md) distinguish predictions from discoveries.
All commands here run in this directory, sequentially, with the pinned
toolchains and repository history. Private sources and dumps go in
`../../.lake/rust10/<variant>-<profile>/`.

## 10.1 — Establish what the compiler did

**Aim.** Test the predictions from 09 on the recycled receiver and find
decisions we can isolate. Use the single Borrowed service from 09 B
at b621d33 with fresh snapshots, default allocator and one stream.
[Environment and rustc commands](data/environment.txt) record rustc
1.99.1, LLVM 23.1.1, default x86-64 target on a Ryzen 7 255 and CPU 4.
Use release settings with LTO off and 16 codegen units across the five
levels. Ordinary release keeps Cargo's defaults. `novec` changes only
loop vectorisation relative to explicit O3.

Rebuild with `python3 matrix.py` and `python3 signs.py ref`. The
[build record](data/ref-build.csv) hashes the ordered source filenames
and contents, normal executable, extra-emission executable, combined
LLVM IR and MIR. Text is ELF .text bytes. Each normal binary must
match the 17 complete direct service traces. [Signals](data/ref-signals.csv)
use normal linked addresses and sizes, static instruction sites and
same-named IR definitions where available. Missing matches require
inspection. Calls exclude tail jumps. Count neither sites nor helper
symbols as dynamic operations.

**Results.** In grid.mir, find `fn sum_words`, Borrowed's `apply` and
`fn scan`. O3 still has the fold, positions, cloned validation and
generic once. In grid.ll search for the demangled function comments.
The rectangle input is readonly, noalias and aligned to eight bytes.
The vector body loads two pairs with that alignment and adds without
no-wrap flags. At O3 the corresponding linked loop in asm is

```asm
1e470  movdqu -0x10(%r10,%rsi,8),%xmm2
1e477  paddq  %xmm2,%xmm1
1e47b  movdqu (%r10,%rsi,8),%xmm2
1e481  paddq  %xmm2,%xmm0
1e48e  paddq  %xmm1,%xmm0       # combine accumulators after loop
1e492  pshufd $0xee,%xmm0,%xmm1
1e497  paddq  %xmm0,%xmm1       # combine lanes
1e4b0  add    (%rdx,%rdi,8),%rsi # scalar tail
```

| Profile | Rectangle bytes | paddq | Scan bytes | Borrowed apply bytes |
|---|---:|---:|---:|---:|
| O0 | 680 | 0 | 369 | 370 |
| O1 | 483 | 0 | 252 | 187 |
| O2 | 675 | 4 | 275 | 190 |
| O3 | 1125 | 4 | 275 | 190 |
| Os | 495 | 0 | 153 | 182 |
| O3 novec | 1117 | 0 | 275 | 190 |
| Ordinary release | 1125 | 4 | in apply | 486 |

O0 calls a separate sum_words. At O2 and O3 the rectangle IR has a
vector reduction. Disabling loop vectorisation removes both the IR
reduction and linked packed adds. [O3 remarks](data/remarks-3.txt)
from a separate build with line information report width two and
interleave two in slice iteration. [Os](data/remarks-s.txt) explicitly
declines implicit vectorisation.

At O3 validation uses Chain try_fold and a closure helper. The update
in once tests fragment state at 1f630, loads an ID at 1f664, checks
the marks bound at 1f66d and checks the cell bound on first visit at
1f684. Its IR has one alignment-one i32 load and two bounds failure
sites. Ordinary release inlines validation and scan into apply but
still calls once at 1c951. Extra emission changed only the ordinary
release hash. In particular the emitted IR puts the update in apply,
so its counts cannot describe the normal executable.

**Conclusion.** Reconstruct the two-pair reduction first. Try to
preserve the fragment-specific validation loops through the update,
where the compiler still handles transitions per ID. Eliminating the
remaining checks and specialising the scan are new hypotheses. The
O3 scan peels an iteration and uses scalar uadd.sat with no stride-one
path. Its loop trip count defeated vectorisation in the remarks.
