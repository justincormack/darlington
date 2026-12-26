# Replaying Experiment 28

[Main report](report.md) · [Backend commands](backend/report.md#evidence-and-reproduction) · [Agent commands](agents/reproduce.md)

## Audit the archives

From this directory in the repository, use Python 3.13 with assertions enabled. The first group works from archived measurements. The backend and agent studies have separate protocols and archives.

```sh
set -e
python3 verify28.py
python3 guards.py
python3 summarise.py
python3 details.py
python3 inspect28.py
python3 follow.py
(cd backend && python3 summaries.py && python3 paths.py)
(cd agents && python3 audit28.py && python3 analyse28.py)
git diff --exit-code -- data backend/data agents/data
```

The two reported guard failures are expected. [verify28.py](verify28.py) rebuilds the development selection from process observations, checks the orders and independent confirmation, and checks each timed executable against its placement and policy. The archives contain code and command records. Read them as data. No external agent calls are required for the audit.

## Recollect the middle-end measurements

Use a separate fresh checkout with the archived protocol and data files, including the first grid and exclusion list. The commands overwrite outputs. Start with no `.lake/e28` in that checkout. The cache key assumes fixed source, policy, driver and toolchain. Reusing it across changes or experiments would invalidate the measurements. Allow several GiB of local space.

The [environment](data/environment.txt) pins Rust 1.99.1 with llvm-tools-preview, x86-64-v3 on Linux, GCC and binutils. Use the repository Lean toolchain for the ordinary Clang reference for hand-written IR. The main LLVM route uses rustc's own opt and llc. The native scripts assume four physical cores numbered 0–3 and siblings 8–11, Linux procfs, 4 KiB pages, Python 3.13 fork multiprocessing, and a working executable [linker capture script](capture.py). The reused 27 imports also set affinity to 4–7. Confirm the host topology and tool hashes before adapting. Avoid other loads on those cores.

```sh
set -e
ulimit -c 0
python3 corpus.py
python3 native.py b0 h0
python3 policy.py
python3 search.py initial
python3 search.py
python3 hold.py freeze
python3 hold.py
python3 trace28.py
python3 archive.py
python3 inspect28.py collect
python3 follow.py collect
python3 stack28.py
python3 guards.py collect
python3 verify28.py
python3 summarise.py
python3 details.py
```

The initial sweep reproduces the old compilation diagnostics. The supported sweep uses the corrected options. The pilot and protocol are recorded for this exact toolchain. Recheck the exclusions and freeze a fresh protocol before collecting on a different build. A new search can select different policies. To test just the published choices in fresh scratch space, keep the committed decision files, run `python3 native.py b0 h0`, then `python3 -c 'from search import admit; admit("b0"); admit("c0")'` and `python3 hold.py`. The two starters supply the hand IR target headers. Read the resulting `tested.json` and `samples` under each scratch case. Do not combine a partial rerun with another search's measurements.

Run archive.py **before** follow.py collect. The latter adds post-selection builds and samples to the same cache. A scratch case directory holds A.bc, rustc B.bc where applicable, original.o, caller inputs, and subdirectories named by the first 16 hex characters of SHA-256 of the policy text plus the padding amount. The unpadded subdirectory holds standalone B.bc, kernel.o and the program or bench binary. Padding variants reuse that object. Driver details are in [native.py](native.py). For example, to inspect the final linked bitmap code after collection, run

```sh
python3 - <<'PY'
from hold import FULL, loc, sp
sp.run(['objdump', '-d', '-Mintel', '--disassemble=work', loc('b1',FULL,16)/'program'],check=True)
PY
```

## Reading the data

* [Corpus](data/cases.csv) gives archive and attempt indices. [Source archive](data/corpus.json.gz) contains exact texts. [Routes](data/routes.json.gz) has preparation commands, caller and input identities, admission, development scores and links from each scored arm to the actual timed binary. [Build records](data/builds/) include tool invocations, errors, executed passes, remarks, hashes, probe peaks and linked graphs. [Object records](data/objects/) include residual frontend dump headers, relocation and section listings on the inspected subset.
* [Grid](data/grid.json), [membership](data/membership.csv), [deletions](data/deletions.json.gz), [candidates](data/candidates.json.gz), [first screen](data/shortlist.json), [confirmations](data/decisions.json) and [frozen assignments](data/frozen.json.gz) reproduce the choices. [Development](data/development.csv) and [loop/vector cells](data/factorial.csv) are diagnostics. Their mix is the geometric mean of the four class ratios.
* [Measurements](data/observations.json.gz) retain raw rows and process medians. In 27 rows the fields are class, first call ns, elapsed ns, repeats. In 26 they are class, round, ns, including warm-up round zero. The shifted 27 class is recorded as class zero within the shifted process. [Scores](data/scores.csv) and [interactions](data/interactions.csv) use within-seed pairing. Class 4 in the interactions means shift. The scores reference for excluded h2 on shifted requests is expanded full itself since standalone default was only timed on the original classes. No qualification is possible there. [Transfer](data/transfer.csv) and [sibling sensitivity](data/sensitivity.csv) retain unrounded decisions and rounded ratios.
* [Traces](data/traces/) hold intermediate IR, remarks or pass headers, stage digests, executable checks and observations. [Occurrence follow-up](data/follow/) contains additional sources, builds and samples. [Guards](data/guards.json.gz) keys stack checks by object digest. [Stack diagnostics](data/stack/) include prologues and separate verification of cleanup variants. Gzip files are UTF-8 JSON. To inspect the exact before-inlining module, use `python3 -c 'from corpus import *; print(read(D/"traces/b1.json.gz")["Before"]["raw"])'`.
