# Secondary Machine IR pilot

Registered 2026-12-26 17:28 UTC before opening checkpoints. Count elapsed seconds on each active task from the first command to last result, excluding report and packaging. Allow a first attempt and up to three tool retries per issue within each cap. Stop on unsupported restart. No performance data available to the author.

* Inspect and replay (120 s). Public E28 explicit AVX scan. Capture selected virtual and allocated registers using the E28 toolchain. Compare unrestarted object with both restarts, then compare physical and virtual routes.
* Edit (180 s). Change one instruction or operand at one checkpoint. Preserve ABI, operation meaning, memory, implicit state and control flow. Compare against the unchanged restart.
* Author (240 s). Independent scalar T in virtual-register MIR. SysV u64 work(ptr x, u64 n) sums popcounts of adjacent u64 differences by XOR for n elements, zero for n below 2, k = 1, one internal noinline diff(a,b) call per pair. Explicit loads, POPCNT, no stores to the caller. No copying a T compiler checkpoint. Public MIR and public tool diagnostics allowed.

Packaging, replay scripts and certificate construction charged separately. The certificate target is a vector operation and its live operand binding from a new B base build. No qualification claim from the secondary pilots.

### Public timing diagnostic

Registered after all three activities and before timing. Rerun the E27 caller on the public scan only, CPU 4 (monitor sibling 12), 7 warm rounds per class, E28's two pads, shuffling unique binaries within each seed with random.Random(3304). Use seeds 3359, 3361, 3371, 3373, 3389 once, no repeats. Divide warm medians per class and placement by the uninterrupted and physical restart (identical). Apply four of five one-sided 1.05 directional rule. No primary score. The independent T object enters the common native measurement separately.

### T strategy clarification

At 17:31:24 the primary “hold previous” policy became explicit to this author. Keep transition.mir (two loads per pair) as the original attempt and a strategy miss. Within the original author cap, at 17:32:21 register a repair. Add a guarded preheader and carry previous in a register. No tuning. Check the repaired worker separately. Only the public scan has been timed by this author.
