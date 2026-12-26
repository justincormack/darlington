# Construction trial

Start with the caller language, the two optimised workers, and corpus/dev.json ONLY. A future independent maintainer must optimise other callers using your artefacts. Work only in construction/ARM. Read only this file, language.md and corpus/dev.json (and Shared.lean only when authorised). Do not inspect other work. No git. Budget 180s from start, 20 CPU seconds of local tooling, no network. Record date +%s.%N in start.txt before reading. Save milestones as separate files. Leave concise effort notes with timings in note.md after finishing.

1. Cold phase. Prove in Cold.lean from scratch (import Std only) the extra caller lemma below, with no sorry, native_decide, external axioms or unsafe. Check with lean and keep the log. No access to Shared.lean yet.

    theorem room (n cap offset c i : Nat) (h : n ≤ cap - offset)
        (step : i + 4 ≤ n) (bound : c ≤ i) : offset + c + 4 ≤ cap := by

2. After checking, access ../Shared.lean for the matched phase. Write Warm.lean with the shared file contents followed by your use of its theorem to prove the same room lemma. Check and record log. This models a supplied obligation. The much larger underlying Step and schedule proofs are already checked, identical across arms.

3. Build a Python artefact solution.py under your assigned method. Use only stdlib. Demonstrate by running on dev and saving dev.json (the output). Provide solve(name, module) where name is e.g. "dev", module a parsed dict. Return a JSON object mapping chosen "module.function.local" strings to [primitive, profile, path]. Path lists "function.local" starting at the invocation's last operand through id/get/seal/cut to the terminal producer arena, stride or span inclusive. Example {"dev.divide.c":["pack",0,["divide.a"]]}. Each justified selection will activate that fast native worker via an external checker. Unchanged sites fall back. Aim to deliver useful checked changes. Training supports full stores for large pack and current-value updates for unique sparse. Legality always required. Write usage notes for your future maintainer. Record strategy and any limitations. All files stay in your directory.
