# Shared machine proof path

The existing Experiment 31 solver environment can express bit-vector queries but has no complete x86 machine semantics. Keep Lean 4.37.1 for the mathematical proofs and use Triton 1.0.0rc4 to symbolically execute the actual linked instructions. Use its embedded solver directly. The experimental Python bridge from Triton into a separately loaded Z3 library segfaulted during a smoke test. No result depends on that bridge. The original local uv setup installed triton-library with z3-solver 5.5.0.0. Only triton-library is needed for the Triton API.

From the repository root use a system Python with pyelftools and Capstone 5.0.7, then run

```sh
uv venv --system-site-packages .lake/e35env
uv pip install -p .lake/e35env/bin/python triton-library==1.0.0rc4
.lake/e35env/bin/python experiments/35-verified-low-level-evolution/smoke.py
```

Accept only explicit UNSAT for each universal bit-vector claim and fail closed on unsupported instructions, unexpected control flow, timeouts or an incomplete path set. Trust Triton's ISA semantics, symbolic evaluator and embedded solver, ELF parsing and the path driver. Use Doppio's Lean decoder independently where supported. A separate Lean model and bit-vector discharge are distinct evidence. Never label solver acceptance a Lean kernel proof of the CPU.
