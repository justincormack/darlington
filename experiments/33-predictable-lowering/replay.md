# Reproduce Experiment 33

[Main report](report.md) · [Native procedure](native/README.md) · [MIR pilot](machine/report.md) · [Proof replay](proof/report.md)

Run from this directory on the original Linux x86-64-v3 setup. Use rustc 1.99.1 with its LLVM tools component (LLVM 23.1.1), Clang 19.1.7, GCC 14.2, GNU ld 2.44, Python 3 with assertions, Capstone 5.0.7 and pyelftools 0.32. Proof replay also uses the pinned Lean 4.37.1, GDB with child debugging enabled and the Experiment 31 Python environment under .lake/e31env including Z3 4.15.4. Use the toolchain of this repository revision. The primary linked inputs use position-independent code and text addresses 0x2000 and 0x2020 before load bias. Internal functions can precede work.

## Offline checks

The source and measurement archives suffice. No fresh authors or benchmark reruns are needed. The build replay places regenerated objects under .lake/e33/build and compares their hashes with the observations. Run with no concurrent collection in the same checkout.

```sh
set -eu
bash machine/install.sh
bash control.sh
python3 replay.py build
python3 machine/certificate.py
bash proof/replay.sh
python3 analyse.py
python3 costs.py
python3 replicas.py
python3 frames.py
python3 compile_cost.py
```

The build check includes the main, edit, maintenance, stress, extra-author and helper-order cohorts. We reproduced 207 object and paired-link builds and the five recorded failures at the same stages. The four unresolved memcpy links and the compaction convergence error are expected in the log. The replay then matched 452 distinct key/placement entries and recomputed all six timing cohorts. Some keys have identical content. `python3 replay.py` alone checks the already-built files and scores. The independent native audits also recompute the check costs, edited Rust comparisons and sibling exclusions.

## How to inspect a result

* [Source tree](src/) contains every delivered worker. The first letter is B scan, C compact or T transitions. The next is H Rust, E macro C or I flat LLVM. A suffix base2 or base3 identifies a separate author. The C-even source becomes task D for benchmarking. Auxiliary control A and manual Machine IR have separate names.
* [Build records](data/build/) and [extra blocks](data/replicas/) are gzipped JSON. For example, `gzip -dc data/build/BHbase.json.gz | python3 -m json.tool` gives the initial IR, every normalised IR, actual pass traces, commands, errors, durations, CPU, RSS, object hashes and both symbol disassemblies including raw bytes. The [compiler driver](build.py) and [cohort definitions](cohorts.py) specify the recipes. Derived forced expansion is a single attribute substitution. Rb uses the basic allocator. N verifies, P runs a cleanup sweep and S performs both inlining stages plus global DCE without cleanup. X permits three instcombine iterations for one post-failure diagnosis.
* [Machine statistics](data/frames.json.gz) replay the archived normalised input through stops before greedy and after frame lowering. Counts include instructions in internal helpers and pseudo-operations. MIR snapshots for the individually traced operations live under [machine](machine/). The [matrix](data/matrix.csv) uses .text size, which can include alignment gaps. Dynamic stack witnesses are in the three native costs tables. No aggregate record means no array, literal struct or named type alloca in the observed post IR. For direct rustc, intermediate-stage columns are blank. The structure predicate counts internal functions conservatively and checks the designated operation family, including the permitted VPERMPS encoding for a dword permutation. T permits repeated static helper sites for the separate stress task.
* [Sessions](data/authors/) store unedited outputs, instructions, launch status, elapsed seconds, token usage and command history. The map and notes fields are in watched. The [proof packets](proof/data/) include blind submissions and masked reviews. No approval is inferred from author assertions alone. The records in [costs.csv](data/costs.csv) charge each author session once and show R3 processing for that phase, including failures. Base rows charge whole-function and recovered arguments separately when issued separately. Later zero argument times mean no new argument was commissioned. Machine costs are summed subprocess durations, with a separate cold-process study in [compile.csv](data/compile.csv). Times in the two studies overlap or repeat work.

## Fresh measurements

Use a separate checkout or a fresh output directory for recollection. No need to run author.py or the proof commissioning scripts. Those require fresh inference and cannot reproduce historical author decisions. The measured cohorts use the exact ordered manifests under data, with CPU 7 and sibling 15. For example, after offline checks run the following with idle benchmark CPUs.

```sh
out=$(mktemp -d)
python3 native/run.py data/manifest.json "$out/primary"
python3 native/run.py data/derivatives.json "$out/derivatives" --parallel
python3 native/run.py data/maintenance.json "$out/maintenance" --parallel
python3 native/run.py data/replicas.json "$out/replicas" --parallel
python3 native/run.py data/layout.json "$out/layout"
```

The original primary used serial guards. The added parallel option changed scheduling for later guard runs. [Native notes](native/README.md) retain both versions, pilot corrections and raw caller identities. Fresh GCC invocations can vary local symbol-table bytes. The commands in that directory assume scratch copies of the manifests. Above we point directly to their tracked versions.

The diagnostic long_guard.py uses the compiled native caller with an extended admission window. slow.py times just those two workers against the original reference. The diagnostic scores come from reloading the archived JSON to keep class order and ties deterministic. Both scripts replace diagnostic observations. Likewise, `python3 compile_cost.py collect` replaces the fresh-process cost archive and `python3 frames.py collect` replaces the machine statistics. The smaller `bash pilot.sh` prints the public mechanism probe.
