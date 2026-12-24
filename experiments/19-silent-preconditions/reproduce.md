# Reproduce Experiment 19

Run from experiments/19-silent-preconditions on a checkout containing
the other studies. Use [the recorded tools](data/host.txt). The
offline arithmetic audit requires only Python 3.13 and this repository.
It executes neither submitted Rust nor archived command strings.

```sh
python3 audit.py
python3 verify_provider.py
```

The second check exercises both requests in a new local directory.
The maintenance sessions have no stored conversation state to resume.
[Their command strings](data/sessions/) are untrusted provenance.
Review the submitted patches before building them.

## Rebuild the submissions

Use a separate checkout. These steps replace measurement files in
that copy. Keep the original data under the work directory. Use a
new work directory because builds, gate traces and CLI executables
are reused inside one study. Code is pinned to Linux and CPU 4 with
sibling CPU 12, as in Experiment 18.

```sh
set -eu
export W=$(mktemp -d)
export RUSTUP_TOOLCHAIN=1.99.1
export HISTORY=$(realpath -m ../../.lake/rust15/history)
if [ ! -d "$HISTORY" ]; then
  export HISTORY="$W/history"
  git init --bare -q "$HISTORY"
  git -C "$HISTORY" fetch --depth=40 https://github.com/BurntSushi/ripgrep.git 985394a19edbe878449bff0086c831a46c79e7af
fi
pin=ba535fb5a34f6d703fc652e8dfc23c0fed78fc74
git -C "$HISTORY" cat-file -e "$pin^{commit}"
mkdir "$W/fetch"
git -C "$HISTORY" archive "$pin" | tar xf - -C "$W/fetch"
(cd "$W/fetch" && cargo fetch --locked --target x86_64-unknown-linux-gnu)
mv data "$W/published"
mkdir data
cp -r "$W/published/pilot" "$W/published/sessions" "$W/published/revisions.json" data/
(date -u; rustc -Vv; cargo -V; lean --version; python3 -V; strace -V
 lscpu; cat /sys/devices/system/cpu/cpu4/topology/thread_siblings_list) >data/host.txt
python3 check_pilot.py
lean material/Model.lean >data/proof.txt
python3 packets.py
cmp data/packets.json "$W/published/packets.json"
python3 builds.py
python3 gates.py
python3 correspondence.py
python3 evaluate.py grade
python3 evaluate.py time
python3 drafts.py
python3 score.py
python3 audit.py --local
```

The [builder](builds.py) extracts the historical ripgrep checkout
used in Experiment 15. It registers the two additional private
modules, then overwrites the two varying files with fresh timestamps
on every build. Each build must recompile the ignore crate. For
each successful build, preserve the release binary before testing
the library with its development test profile. Gates and timings
run the same archived executable. Compare source and binary hashes
within each run. Another installation may produce different hashes
or filesystem counts.

The [fixtures](gates.py) set HOME and XDG_CONFIG_HOME to an empty
configuration directory and use one thread with sorted paths.
The six roots each use eight flag combinations. A mismatch index
is eight times the zero-based path index plus the mode index.
The larger workload contains 512 leaf directories with two files
each, grouped under 13 parents. Trace all threads with strace.
Count every file operation with the indicated suffix, including
unsuccessful probes. The measurement concerns directory metadata
and nested exclude work. It is not a general measure of all I/O.
The timed runs have no tracing. Timings are elapsed nanoseconds
including process startup, with stdout redirected to /dev/null.

## Repeat the agent experiment

This consumes live inference quota. Use a different empty checkout
and a fresh work directory. Follow the preparation above but omit
the copy of pilot, sessions and revisions.json. Run the following for the calibration
before check_pilot.py.

```sh
python3 dispatch.py pilot
```

After generating and checking all controls, dispatch the two main
blocks, then review every patch and command record before grading.

```sh
python3 dispatch.py
python3 evaluate.py tidy
python3 revisions.py
```

The [dispatcher](dispatch.py) uses the configured Codex CLI default
and ephemeral workspace-write sessions in temporary directories
outside this repository. Non-interactive approvals may fail. Only
the requested file is collected. The monitor records nonempty file
changes at 40 ms intervals. An expired session loses its process
group. Its last observed file remains eligible for grading. Token
usage for an interrupted turn can be missing. An infrastructure
failure without a completed turn stops the run. The tidy command
normalises blank context lines in unified diffs and verifies that
they reconstruct the exact submitted source. New agent decisions
are observations and may differ from the published ones.

To render the session chart run `python3 plot.py` with Matplotlib.
On a replay of the archived submissions keep revisions.json.
A fresh agent run obtains its own intermediate diffs with revisions.py.
The local audit reverses them and checks every recorded version hash.
For the original host, run audit.py with --local after setting W to
the directory containing the compiled binaries. The main audit
compares recorded digests and re-derives tables without the binaries.
