# Reproduce the pass inspection trials

Use this directory on the original x86-64 Linux host or another x86-64-v3 host with the recorded Rust toolchain and its LLVM tools, GNU binutils, GCC, Python 3.13 and taskset. The [manifest](data/manifest.json) specifies versions, original packet hashes, clocks and the randomised schedule. The physical core assignments are 6 and 7 with SMT siblings 14 and 15. Check topology and paths before adapting. The session harness sets affinity. Reuse of the Experiment 27 graph walker imports its context, so the evaluator restores the intended core set before native work. Scratch storage is in the repository's .lake/e28-agents. All paths below are relative to this document.

## Verify archived results without native rebuilding

```sh
python3 audit28.py
python3 analyse28.py
git diff -- data
```

[Audit](audit28.py) checks the manifest sources, separate session identities, common controls, packet evidence, timing-based selection, exact object and executable hashes against the public replay, driver regimes, independent final inputs and stored replay. [Analysis](analyse28.py) regenerates the CSV files. Measurements sharing exactly the same binary, regime and placement use the same row. No merging by an approximate fingerprint. The linked graph starts at work and follows direct branches and calls within mapped kernel text, preserving read-only data and distinguishing external transfers. The walker and its limits are described in [Experiment 27](../../27-representation-optimisation/reproduce.md). Code counts are static. The stores column counts a subset of explicit memory moves, excluding stack references through rsp. It is not a traffic measurement.

[Frame analysis](frames28.py) checks direct branch and call paths of the 36 nominations using the recorded linked disassembly. It tracks the observed push, pop, direct stack addressing and fixed frame operations. This is a check on this instruction subset only. The audit also checks the reachable object constants for all 16 permutation masks of each final C compact worker.

| Artefact in data | Contents |
| --- | --- |
| pilot.json.gz | Calibration builds at seed 23 including the direct native control, optimised bitcode, full and lean routes, and targeted controls |
| goals.json | Identical reference and lean starter measurements issued within each task/block |
| TASK-evidence.json.gz | Initial and final IR, disassembly, pipeline trace and selected before/after dumps and diffs |
| TASK-ARMNUMBER.json.gz | One session, including launch prompt, initial hashes, ordered command records, registered source snapshots, clock, timings and diagnostics |
| nominations.json | Public choice at each deadline with zero-based proposal index or −1 for starter |
| sessions.csv | Per-session accounts, including partial usage and counts of commands mentioning evidence paths |
| replay.json.gz | Rebuilt source/pipeline identities for each distinct pair with a public linked binary |
| reserve.json.gz | Keys, candidate identities, commands, resulting IR, disassembly, linked graphs, original and shifted layouts, raw timings and activity on siblings |
| classes.csv | Timing by label, regime and class, with per-placement worst ratios and sibling sensitivity |
| code.csv | Every independently tested binary and placement, linked size, selected instruction counts and entry offsets |
| deliveries.csv | Clock, score, qualification and counterfactual full/lean controls for each choice |
| contrasts.csv | Ratios for B divided by A and C divided by B within each task, block, cutoff and regime |

A timing row in a public or independent record has four fields in order. They are class, first-call ns, timed total ns and number of calls. Class time is the median total / calls across rounds. For paired measurements take the per-class median of the three seed-specific ratios within a placement. Take a geometric mean across the two placements per class. The largest of the four ratios is primary. The geometric mean across classes is secondary. Nanosecond fields are absolute request times, agent and build clocks use seconds. The clean column omits seed pairs with observed sibling activity. An empty sensitivity value indicates a missing placement.

To inspect an agent's nominated source and its linked hot path, use ordinary gzip and JSON readers.

```sh
python3 - <<'PY'
import gzip,json
def read(name):
    with gzip.open('data/'+name+'.json.gz','rt') as f:
        return json.load(f)
d=read('reserve')
tag=d['keys']['bitmap-C1/80']
print(d['cases'][tag]['src'])
print(d['results'][tag]['artifacts']['original-0']['linked'])
PY
```

## Repeat native checks and measurements

Review experimental code first and run in a separate scratch checkout on the matching host. These commands replace generated measurements. Do not execute archived command transcripts. The scripts compile recorded Rust or LLVM IR through the frozen trial pipeline.

```sh
ulimit -c 0
python3 nominate.py
python3 reserve.py
python3 replay28.py
python3 analyse28.py
python3 audit28.py
```

The [reserve evaluator](reserve.py) compiles nominated cases, exact full and fixed lean controls, standalone [reconstructions](recovery28.py) and fresh native controls. It replays stored bitcode, validates with the separate C caller, ABI probe and protected pages, links with two text prefixes, then measures in seeded shuffled order. Each case is also checked with adjusted caller lengths. The [public rebuild](replay28.py) recompiles recorded sources with the recorded pass sequence and compares object and binary hashes, even where the original public test failed. This public replay uses no hidden measurements and does not advance unsuccessful proposals.

## Run new agent trials

Start with an empty data directory in a new worktree and a fresh scratch tree. Review the [protocol](protocol.md), the [launcher](study.py) and the [public tool](trial.py). The pilot uses [common.py](common.py). Run python3 common.py, then python3 study.py freeze and review the new manifest and calibrations before python3 study.py launch. This requires 18 authenticated Codex CLI sessions with tool permissions. Each receives its own temporary directory and session. The isolation relies on instructions and CLI sandboxing. It is not a confidentiality guarantee. CLI defaults, model availability, system load and source choices may differ.

Inspect the new attempts with python3 nominate.py inspect and update any activity exclusions with explanations before freezing. Record nominations before any external timing. Then follow the native commands above. For a changed toolchain, confirm the ordinary compiler and IR replay correspondence again. Do not weaken the identity checks purely to force an old archive through a new compiler.
