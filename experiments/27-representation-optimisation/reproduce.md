# Reproduction

Run from `experiments/27-representation-optimisation` in an otherwise idle scratch checkout. The native driver and generated candidates require Linux x86-64-v3. The scripts use logical CPUs 4–7 with siblings 12–15. Adapt these assignments on another machine and record the changed manifest. The original uses Python 3.13, GNU binutils, Debian GCC, the pinned Lean toolchain's Clang, and rustc. See the [manifest](data/manifest.json) for versions. The command for LLVM IR locates Clang with `lean --print-prefix`. No extra Python packages are needed.

## Inspect archived decisions without executing native candidates

```sh
taskset -c 4-7 lean Models27.lean
taskset -c 4-7 python3 audit27.py
taskset -c 4-7 python3 analyse27.py
taskset -c 4-7 python3 results27.py
git diff -- data
```

The audit checks unique session identifiers, packet and implementation hashes, correspondence with recorded rebuilds, public scores, nominations, placement and workload coverage and retained permutation rows. Analysis regenerates five CSVs. The additional leaf and sibling checks can be reproduced from the same archive with `python3 leaf27.py` and `python3 sensitivity27.py`. The identity check binds the object to the exact source via [replay27.py](replay27.py). The stored hashes alone cannot verify a compiler.

Each optimisation record, e.g. `data/compact-HD1.json.gz`, contains its prompt, exact starter, baseline sample, command log, recorded attempts with source, compiler and test outcome, last watched file and available usage. `HD1` denotes Rust discovery, block 1. Activities D/L/R mean discovery, local and repair. Q indicates a separate question packet. Numeric attempt indices are zero-based. A nomination of −1 uses the assigned starter, null means no submission. The [review script](review27.py) can show implementation changes for a wave by number.

```sh
python3 - <<'PY'
import gzip,json
def read(k):
    with gzip.open('data/'+k+'.json.gz') as f:
        return json.load(f)
k='compact-HD1'
i=json.load(open('data/nominations.json'))[k]['picks']['live84']
r=read(k)
print(r['starter'] if i==-1 else r['attempts'][i]['src'])
print(read('replay')['records'][k][1+i]['linked'])
PY
```

[Sessions](data/sessions.csv) counts attempts, valid executions, distinct sources and linked graphs, time and available tokens. [Deliveries](data/deliveries.csv) gives the frozen live policy and three descriptive alternatives. Empirical ignores the T gate, enforce imposes it on S, narrow treats plain permutation as local and still admits explicit uniform-block decisions. All apply the same public nomination rule. The latter alternatives never replace a score in the live analysis. [Contrasts](data/contrasts.csv) flags incomplete blocks and assigns zero gain to missing cells for sensitivity. [Diagnoses](data/diagnoses.csv) lists each intervention and the delay until another build. [Binaries](data/binaries.csv) reports entry, bytes, instruction counts, class medians, first-call and warm means, binary hashes and sibling ticks. Entry is decimal. Text is the sum of bytes reached from work by following fallthrough and direct branches or calls through kernel-owned executable sections in the exact mapped link. External targets are listed separately. Data sums kernel read-only map contributions before allowing for merger. The graph digest retains instruction order, registers, addressing, reached padding and static data, with internal branch targets indexed and local RIP displacements normalised. Different digests can implement identical decisions. [Tables](data/tables.csv) contains recovered bytes at both placements.

## Rebuild and remeasure

Native replay compiles and runs generated code. Use an isolated, disposable environment after reviewing the records. These commands replace outputs in the scratch checkout. The independent common gate precedes any reserve timing. A failed delivery remains failed. A fresh placement or different compiler can change results.

```sh
ulimit -c 0
python3 controls27.py
python3 pilot27.py
python3 classify27.py
python3 repair27.py
python3 replay27.py
python3 leaf27.py
python3 reserve27.py
python3 tables27.py
python3 sensitivity27.py
python3 analyse27.py
python3 results27.py
python3 audit27.py
```

The historical pilot predates the small ODD macro change in the C caller for the repair task. Keep its historical timing and binary identities separate from regenerated ones. The optimisation records include object and executable digests, and replay requires identical rebuilds using the original toolchain and flags. The [reserve archive](data/reserve.json.gz) includes shuffled order, exact binaries by hash, disassembly and every clock sample as class, first-call ns, batch ns, repeats. Repair deliveries take the correctness gate without timing. Each timing process has one first call per class followed by repeated calls. The fresh comparison uses the first four calls labelled first, one per class in the first round of each process. It excludes loader and allocation time.

## New sessions

For a new study use a fresh directory in a separate checkout, keep only controls, pilot, manifest and calibration records under data, and leave the originals intact. `python3 launch27.py search` requires matching manifest and a configured Codex CLI. It launches at most four fresh sessions via the Experiment 23 helper, each in a temporary packet directory. To log load from the start run `python3 observe27.py PID` during search using the Python launcher's PID. Follow with `python3 questions27.py` for the separate understanding exercise. The local CLI model and scheduler are experimental inputs. Independent search will produce different edits. Review the new activities before evaluation and update the [reading ledger](classify27.py) accordingly. Rebuild from classification onwards. Re-freeze any intentionally changed environment with `python3 launch27.py freeze` before launching trials. The scripts refuse to overwrite existing search sessions.
