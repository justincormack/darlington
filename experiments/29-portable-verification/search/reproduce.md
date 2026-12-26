# Search replay

Run in `experiments/29-portable-verification/search` in the checkout, with the Linux x86-64-v3 toolchain and versions in [manifest.json](data/manifest.json), including rustc's LLVM tools, GNU binutils, cc and the repository Lean toolchain. No Python library installation needed. The manifest check queries local tool versions, including the Codex CLI. Only fresh sessions invoke inference. Host CPUs 5–7 and sibling 13 are hard-coded. Verify availability and topology before running new measurements. All scratch executables live under `.lake/e29-search` or temporary directories.

Read and audit archived choices and scores without launching agents or executing candidate code.

```sh
python3 nominate.py inspect compact-C1
python3 audit.py
python3 replay.py
```

Each `data/{compact,bitmap}-*.json.gz` is a single session. Read using `gzip -dc` or `study.read`. The prompt, packet hashes, changes, compressed command log, watched files at exit, timings, source, proof, pass sequence, command lists, sampled observations and available token counts are retained. The authoritative source for a submission is the attempt snapshot, including failed attempts. Public picks in [nominations.csv](data/nominations.csv) use zero-based ordinals. A pick of −1 is the common starter in [pilot.json](data/pilot.json). For the [extension](continuation.md), −1 instead denotes compact-C1 attempt 7. In `contrasts.csv`, ordinary selects each author's public best full rustc trial, passes/N is public custom trial N, rustc/N is its ordinary replay, starter crosses the custom pipeline onto the starter, shorter removes the final pass when separable. The extension's own entry excludes its inherited fallback.

To rebuild, recheck and time in a disposable copy, run the following. This overwrites the reserve, replay and derived tables. Expect timings to change. Reproduction requires exact object and placement-zero linked identities for live nominations. The reserve JSON includes linked disassembly and constants, hashes, build and proof checks, timings and original paired observations. The ordinary replay is a separate identity and validity audit for every submitted Rust source including failures.

```sh
python3 reserve.py
python3 audit.py write
python3 replay.py run
python3 audit.py
```

To repeat the primary study with new independent agents, use a separate clean checkout and remove the old gzip records there. Run `python3 study.py pilot`, `python3 study.py freeze`, `python3 study.py launch`, review scope with `python3 nominate.py inspect`, then run `python3 nominate.py freeze` before any reserve checks. The specific continuation is deliberately tied to the original C1 source, proof and ordinal. For a new study re-register any continuation against its actual first qualifying case. In the archived study we used `python3 continuation.py run`, reviewed output, then `python3 continuation.py freeze`. Each launch bills new CLI activity. Task isolation uses temporary working directories, workspace-write CLI mode and explicit instructions. The log records completed commands and final text, plus available CLI usage. It cannot recover partial inference or commands interrupted on timeout.

To inspect the post-selection coverage probe, run `python3 transfer.py`. Regeneration after rebuilding the reserve uses `python3 transfer.py run` and requires Capstone 5.0.7 and pyelftools 0.32. This imports the fixed compaction and stack checkers in adjacent subdirectories. The recorded [probe](data/transfer.json.gz) includes module hashes and one result per binary. The public, reserve and ordinary trials have no Capstone or pyelftools dependency. Run `python3 findings.py` to print the main aggregates from archived files.

The evaluator corrected a duplicate-proof bookkeeping issue before timing. The pilot bitmap tactic body and C submission differ only by a final newline, which the original trial checker strips when inserting tactics. The reserve loader now compares that canonical form. The first loader attempt stopped before running any reserve checks or observing reserve performance.
