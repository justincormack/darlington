# Reproducing Experiment 24

Use this directory in a disposable checkout on the pinned x86-64 Lean 4.37.1 toolchain with Python 3.13, leanc and GNU binutils. Keep Experiments 21–23 available. The scripts reuse their proof checker and archives. Set a new scratch directory and leave CPU 4 and its sibling 12 quiet during timings. Commands without a check flag that collect measurements replace the corresponding data.

```sh
export W=$(mktemp -d)
python3 baseline.py --check
python3 baseline.py
```

The first command reads the archived measurements. The second rebuilds and reruns the alias, reservation and order controls without modifying the earlier experiments. Only run after reviewing the archived sources.
