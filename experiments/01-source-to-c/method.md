# Reading and reproducing the measurements

From the repository root, use the pinned Lean toolchain, Python 3.11 or later and GNU binutils on Linux. The standard library suffices. Set `BENCH_CPU` to choose an allowed logical CPU. The default here was 4. The runner pins itself and its children, including the compilers. No frequency or sibling-core isolation was imposed. These are warm page-cache measurements on a shared, boost-enabled machine.

Run the complete experiment with `./scripts/reproduce`. It runs the smoke test, the four matrices and the Lake edit tests serially. For individual steps use the following commands.

```sh
python3 scripts/build.py
python3 scripts/suite.py inspect Fusion  # checks and inspectable builds
python3 scripts/suite.py run Fusion      # checks, timings, verification and tables
python3 scripts/suite.py summarise Fusion # reanalyse local timings
python3 scripts/incremental.py           # after run Fusion
python3 scripts/edits.py                 # interpreter edit follow-up
python3 scripts/verify.py                # independently check versioned samples
python3 scripts/analyse.py               # regenerate versioned tables from retained data
```

Substitute `Reduction`, `Update` or `Expression` for `Fusion` in suite commands. Reruns replace scratch outputs under `.lake/experiment/<Family>/` and leave versioned data intact. See `raw/` and `tables/` there for the new run. The runner keeps generated tests, IR, C, disassembly, command log, Lake log and link response file in that workspace. Each recorded family has a corresponding retained directory under [raw](raw/). The full script also regenerates the expression specialisation and compares its source and proofs with the committed files.

## Correctness and timing

- Substitute one source file for Candidate.lean in a private Lake project. R is the ordinary release build. Take its unchanged Main object and flags for all manual links. Check R3 matches the Lake candidate object by SHA-256. All levels 0, 1, 2, 3, s and z use the same retained C per variant. Flags and commands are recoverable from the smoke log and scripts. The common export fixes ownership, and noinline on that boundary prevents the harness absorbing the kernel.
- Build a separate native differential test with the external name removed, placing each implementation in its own namespace. Check eight edge cases including empty, parity extremes and UInt64 boundaries, then 256 deterministic cases with seeds 42–297 and lengths cycling from 0 through 96. Proofs apply to the underlying Lean definitions. Neither tests nor proofs establish compiler correctness.
- In separate diagnostic builds, trap on an unexpected reference count at kernel entry for 23 nonempty inputs per regime and variant. This checks the outer object only. For sharing, use the original again after timing and compare its aggregate XOR-based checksum across all builds. Unique invocations transfer the sole reference. For list reductions, final input release is timed when the kernel owns the last reference. Update may return the same storage, in which case release follows the checksum outside timing. Destruction of the retained original is outside timing. This matters when comparing regimes.
- Generate each input immediately before timing using the upper 32 bits of a UInt64 linear congruential generator, seed 42 plus invocation index. Exclude generation, result checksumming and printing. Use two monotonic clock reads per call, three warmups per process and 524288 elements per timed batch. The cost of reading the clock is included. Three sizes give 2048, 128 and 16 calls per batch. Compare returned checksums including warmups. Optional perf counts cover the whole process including setup, one run at 4096 elements per O3 variant and regime.
- Randomise configuration order within matched rounds with Python seed 4711. Use five screening rounds and nine independent follow-up rounds for every contender. Each runtime observation starts a fresh process. Analyse the follow-up separately. No outlier removal. For a median of paired ratios use the second and eighth ordered values of nine (96.1% distribution-free coverage under independent continuous sampling). Screening uses the range of five (93.75%). These intervals are exploratory, with no correction for choosing among multiple settings.

## Cost and selection tables

- `raw/<Family>/runtime.csv` records total timed ns per batch. `build.csv` records wall and CPU ns and peak KiB per process. `sizes.json` lists C SHA-256, C bytes, candidate object .text section bytes including wrappers, executable bytes and object SHA-256, in that order. Object size includes code the linker can discard.
- `<Family>/costs.csv` reports medians and IQR. Candidate time adds the separately sampled Lean time for the variant and round to each C time. Clean time sums wall times of five forced serial invocations in a scratch directory, including a fresh candidate elaboration, candidate C compilation, harness elaboration, harness compilation and link. Verify regenerated C against the retained C, compile the retained candidate and link the fixed harness. This measures compiler work without Lake orchestration or parallelism. The incremental test uses real Lake builds at release settings, changing the initial accumulator each round and checking the object changed.
- `results.csv` reports ns per call, IQR, paired ratios and the Pareto frontier computed from median runtime, candidate time and text size. Frontier membership is descriptive, including misses. Nearby points may be indistinguishable. `Lake` is the independent runtime baseline, represented by its identical R3 object for cost and frontier comparisons.
- `selection.csv` identifies the lowest median time per variant and scope among settings whose upper runtime ratio bound is at most 1.05. Release always qualifies as its own baseline. A saving requires an upper paired cost bound below 1 and no unresolved cheaper reference that could erase it. A verdict concerns the selected pair on this host. Noise can change the ranking of nearby flags. All cost ratios divide by the selected reference cost in the same scope.
