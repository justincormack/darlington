# Post-freeze repair of the shared miss

All six final versions reported an unknown incoming r10 on all three hand IR builds. This was seen in the raw scores before independent reviews. No earlier result changes. Begin around 15:14 UTC.

Try a small repair to T1 and D1 outside the matched budgets. Read MD2 only for development. Offer the role for the remaining four-word groups, checking the arithmetic and actual prelude or treating it explicitly as the conditional entry obligation. Require the existing iteration rules including correct flags, extent, contribution and live state. Compare against an unchanged run, check both widths and pads, perturb the new evidence, and repeat the full fault suite. Record new work and any additional missing facts. MD1 and MD3 are known related misses, so transfer to them is diagnostic. Cap at four minutes of coordinator time. Stop on exhaustion even if incomplete.

## What changed

A single extra rule in [rescue.py](rescue.py) recognises the MD2 prelude. It checks the instruction sequence from work, including the two saves, and supplies the missing initial value to each existing hypothesis generator. The counter is in groups of four even though an iteration consumes eight words. For n ≥ 8 the initial sequence computes

```text
r9  = n − 4
r10 = ((r9 >> 2) + 1) & ~1 = 2 × floor(n / 8)
```

After i processed words, r10 holds twice the number of remaining complete eight-word blocks. Adding −2 cannot underflow on the nominated domain. JNE continues exactly when i + 16 ≤ n. [Counter.lean](Counter.lean) proves both arithmetic statements over naturals, assuming the indicated decoding of the shifts, bit clear and flags. The existing instruction rules check the loop itself. R8, R9 and YMM0 are designated live through the loop and absent from both authors' inferred role reports. The recorded body instructions leave all three unchanged. The prelude and independent maps agree on the RBX and R14 saves.

The first run using MD2 and the proposed role passed. The unchanged checker on the same bytes remained open. The first test on MD1 and MD3 then succeeded at both placements, including the dword loads. Requiring the matching sidecar or enabling the rule directly gave the same results. Supplying three times the block count instead of twice produced no acceptances. Asking for a different role label left the new rule disabled. See [all results](data/rescue.json.gz).

Both adapted checkers returned the correct addresses and width on all 68 intact links. Neither accepted any of the 17 in-loop faults. Both accepted seven of eight valid variations. Initial-cursor corruption was refused by their prelude checks. The bad reduction and tail were accepted locally. These are supplementary checker returns with an independent operand review of the original bodies. They do not replace primary review decisions. The sequence matcher is specific to this prelude. These three misses turned out to require one repair.

Diagnosis began at about 15:13:44 UTC. The diagnostic was registered at 15:13:59, first working MD2 at 15:14:29, both full comparisons at 15:14:47 and the arithmetic proof at 15:15:08. Charge roughly 84 seconds including initial inspection, patching both routes, the negative tests, replay and proof. This excludes reporting, the already available maps and the initial implementations. Run `python3 rescue.py` and `lean Counter.lean` here after restoring the study links. The generated source is available from `rescue.patch('T1')` and `rescue.patch('D1')`.
