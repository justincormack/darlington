# Reproduce Experiment 22

Use a disposable checkout of the repository, including Experiment 21,
with the pinned Lean, leanc, Python 3 and GNU binutils. Run from this
directory. The scripts replace their respective records under data/.
Use a fresh work directory for generated source, object files and
executables.

```sh
export W=$(mktemp -d)
python3 controls.py
```

[controls.py](controls.py) imports the external checking template from
Experiment 21 and instantiates it with the public target and answer.
[common.py](common.py) reads the archived queue reference, checks its
source identity and matches the contract. No agent sessions are needed
to reproduce the evaluator controls.
