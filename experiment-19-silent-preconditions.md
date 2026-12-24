# Experiment 19 — When a caller quietly stops supplying a guarantee

**Completed.** [Results and recommendations](experiments/19-silent-preconditions/report.md) ·
[Reproduction and audit](experiments/19-silent-preconditions/reproduce.md)

## Aim

Experiment 18 disclosed each change of contract. This time the issue
asks for a routine multi-file upgrade. The maintainer must discover
whether an existing optimisation is still justified. Does a short
statement of the assumption help? What does a proof add on its own
and with the summary? Does a maintainer request either before editing?

## Protocol

Calibrate the issue format on two independent grid tickets. Reserve
new ripgrep cases for evaluation. Reuse the real implementation and
change of lookup behaviour from Experiment 15 with the producer
factored into separate Rust files. Use both a changed guarantee and
a similar upgrade that preserves it. Keep the optimised starting
file, reference, issue, ordinary tests and budget common. Vary the
producer behind the interface. Never give the maintainer the hidden
acceptance cases or its sibling's results.

| Arm | Summary present | Proof source present |
|---|---|---|
| Base | No | No |
| S | Yes | No |
| P | No | Yes |
| SP | Yes | Yes |
| R | Available by explicit request | Available by explicit request |

Run two randomised complete blocks, each with a fresh ephemeral
Codex session per issue and arm. Allow 110 seconds per session and
at most three concurrent sessions. As in 18, use separate temporary
directories and procedural separation. Track evidence requests,
the first observed Rust edit, final file and elapsed turn times,
command use and token counters. A request is early only when served
strictly before the first observed source change. Review command
records. Access alone cannot establish understanding.

## Decide before evaluation

Freeze the gates and baselines before dispatch. Check ordinary
upstream tests, actual CLI behaviour on withheld files, integration
of the replacement provider and preservation of useful lookup
savings independently. A correct rollback loses the optimisation.
A broken release can still pass ordinary tests. Score each issue
separately and report the cost of safe but unnecessary changes.
Record final-file time to correctness, charging unsuccessful jobs
the full budget in the restricted mean. Report the joint outcome
of integration, correctness and preserved savings.

Use measured file operations as the primary performance criterion
and repeated wall times as a secondary check on a fixed workload.
Record proof scope, preparation, inference volume and limitations.
Two repetitions per cell support diagnosis of this case, with no
claim about general error rates. Keep retrieval experiments small
until there is evidence for additional infrastructure.

## Frozen scoring details

Use B for base. The two releases are called covered and relaxed
only in the evaluation files. Neither agent issue mentions the
shortcut. Both require integration of the new parent and child
queries. Review those calls and preservation of embedded tests.
Run the upstream ignore library tests, 48 command comparisons
and output checks on a larger tree using three flag sets.

For each flag set sum filesystem trace lines ending their pathname
in /.git or /.git/info/exclude. Allow loss of up to 10% of the saving
between the unoptimised reference and the intended safe version,
and no increase if the latter saves nothing. Require all three
sets to qualify. Count savings only alongside correct integration
and matching behaviour. For the secondary elapsed-time check use
one warm-up and nine shuffled rounds of default and relaxed searches
on CPU 4, pairing each executable with its release reference.
Exclude incorrect outputs. Report numerical variation rather than
optimising for these trials.

Preserve all outcomes including timeouts, failures and conservative
rollbacks. Score the effect of the summary with and without the proof
and vice versa. Compare R with B and SP separately. Count an evidence
request even if it arrives after editing, but report that distinction.
