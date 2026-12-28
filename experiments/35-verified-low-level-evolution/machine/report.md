# 35.1 · Machine tools for A2 and B

**Proceed with both linked builds.** Doppio decoded every byte in the three selected functions of each pilot. This establishes feasibility of an independent decoding check. Full correctness of either pilot under Kraken semantics remains open here.

## Route and pins

The [Doppio proof guide](https://github.com/leanprover/doppio/blob/83734e6c1ea9fd9afcfa489e7d4fb64cebf7ac47/PROOFS.md) describes a separate algorithmic model and refinement to con-leche, routine contracts conditional on callees, then composition to discharge these dependencies. AsmRead produces Kraken directive lists from assembly. X86WP proves instruction, loop, memory and SysV call rules from the machine model. Doppio's acceptance guarantee allows other outcomes and cannot by itself establish our arithmetic contract.

The [byte layer](https://github.com/leanprover/doppio/tree/83734e6c1ea9fd9afcfa489e7d4fb64cebf7ac47/Doppio/Bytes) uses Decode to read an instruction and length. `Doppio.Bytes.Holds` in Walk.lean relates successive section offsets to resolved directives, labels and data. `resolve_meaning` in Meaning.lean relates the resolved and symbolic interpretations. Doppio trusts the decoder and the CPU interpretation. Its placement and composition proofs concern its own binary.

Used release-20261224 commit `83734e6c1ea9fd9afcfa489e7d4fb64cebf7ac47`, vendored Kraken `kraken/f354d1e3`, only Kraken.X64.Semantics with its dependencies and Doppio.Bytes.Decode. No patch, con-leche build, X86WP build or full Doppio replay. Selected this repository's Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36) in place of upstream 4.37.0. Host Linux x86-64, GCC 14.2.0, binutils 2.44, Python 3.13.5, pyelftools 0.32. File digests in [setup.log](setup.log).

## Checks

[Probe](smoke.log) uses a nine-instruction, 21-byte linked function pair. A C driver checks the Cartesian product of 0, 1, 42 and UINT64_MAX against unsigned 128-bit addition. Lean checks equality to the extracted section by reduction. `probe_decode35` proves exact CALL, both RETs, ADD and ADC terms and lengths (axioms propext and Classical.choice). Kraken's Instr.interp and Effects.run 0 execute the decoded instructions on all 16 pairs. Each run checks the PC trace, stack return, RBX and RDX:RAX sum. Both sets passed. This is finite testing with synthetic mapped stack bytes, a fixed undefined-value seed and access requests granted. Memory permissions and total correctness remain unproved.

| Linked pilot | Instructions | Bytes | Direct call targets | Check wall s |
|---|---:|---:|---|---:|
| [B base](asm-base.log) | 60 | 209 | 401234, 401265 | 1.394 |
| [B edit](asm-edited.log) | 60 | 206 | 401234, 401262 | 1.275 |
| [A2 base](rust-base.log) | 75 | 247 | 4011d0, 401200 | 1.318 |
| [A2 edit](rust-edited.log) | 78 | 255 | 4011d0, 401200 | 1.349 |

Addresses are hexadecimal. Logs include ELF digests, ranges, bytes, GNU disassembly and Kraken terms. Python reads sized ELF symbols from a single non-PIE image and extracts file-backed executable PT_LOAD ranges. Lean evaluates each suffix in sequence. Python compares byte partitions and direct targets with objdump, requires complete disjoint coverage and checks direct successors and fallthroughs land on instruction boundaries within the selected set. A second Lean run checks by kernel reduction the length, flow class and signed displacement on each isolated instruction slice. [Negative controls](negative.log) rejected a CALL into the middle of the first callee instruction and an unsupported F3 prefix, using fresh identities.

ELF extraction, proof generation, cross-instruction coverage checks and address arithmetic are trusted software. Full operand listings use Lean evaluation. No theorem equates Kraken instructions to another symbolic executor. A call to a different valid instruction boundary could pass. Return destinations, runtime effects, ABI preservation, external data references, loading at the linked addresses and CPU conformance require separate evidence. The pilot checker excludes indirect calls/jumps and syscalls. The pinned decoder covers a limited opcode table and excludes VEX/EVEX, repeat, segment and lock prefixes. No unsupported encoding occurred in the four selected sets.

## Replay and effort

From this directory with the pilot binaries built, use Bash. A fresh cache avoids reusing previous builds.

```bash
export KRAKEN35=$(mktemp -d)
./setup.sh
./smoke.sh
./negative.sh
for f in ../pilot/{asm,rust}-{base,edited}; do
    ./decode.py "$f" $(nm -S "$f" | awk '/35$/ {print $4}')
done
```

Initial shallow filtered Git checkout stopped after 49.34 s of slow individual fetches. Archive extraction overlapped that attempt (12.66 s), first Kraken build took 8.26 s and decoder compilation 0.38 s. The checker initially collided with Lean's `control` name and the trace used a missing Int64.toNat field. Renamed the classifier and used the bit-vector projection. Fresh pinned replay took 11.88 s download/extraction, 6.74 s Kraken and 0.37 s decoder. CPU breakdowns are in the logs. Agent interval approximately 11:53:17–11:59:00 UTC (5 min 43 s shared machinery, including concurrent waits and pilot decoder runs). No token meter. Total scratch use under 100 MiB. No charge here for proving a pilot routine. The linked checks are separate from proof authoring.

An earlier assembly build had different ELF identities. Its [base](asm-base-first.log) and [edit](asm-edited-first.log) exploratory decodes predate the per-slice proofs. The table uses the later replay and digests rechecked against the pilot files at 11:58:51 UTC.
