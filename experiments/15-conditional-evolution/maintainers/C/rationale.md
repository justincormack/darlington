# Retained alternatives

Keep upstream/ runnable and untouched as the baseline. The independently
replayable skip.patch produces ship/ from that baseline. Both alternatives
stay available at each step. The common test gate can compare their CLI
behavior. The optimization is worth keeping in both equally weighted modes
while its premises hold. If review fails to establish them, narrow the edit
to the provable cases or ship the baseline.

## Why the edit applies

1. At add_child_path, git_exclude implies a metadata probe of the same
   directory's .git, regardless of git_ignore or require_git. None can only
   mean there is no usable .git under the brief's assumptions of stable,
   accessible Linux trees with successful metadata for existing paths.
   A skipped probe would invalidate this inference.
2. With None, resolve_git_commondir returns the local .git path without
   side effects. The only file considered here is its info/exclude child.
   That child cannot exist. Disabled excludes and all Some cases, including
   worktree files, retain their original behavior.
3. On Linux create_gitignore adds no patterns for that missing path.
   Building an empty set succeeds and introduces no error or diagnostic.
   Both empty matchers return Match::None before reading their differing
   roots or scratch storage. The two uses of this matcher only call matched.
   The edit leaves has_git, parent traversal, rule order and errors intact.
   Internal Debug details and volatile locations are outside the contract.

## Evidence and limits

The supplied baseline reports 912 passing tests, matching CLI fixtures,
470 fewer statx calls per walk with excludes enabled in each mode, unchanged
counts when disabled, and a median 4% saving with wins in 8 of 9 pairs.
Those are prior measurements. I expect the same direction on similar trees
while the avoided lookup exists. I have no advance change list or outside
evidence. Setup inspected the source and confirmed only dir.rs differed.

policy.py compares the actual current source with the reviewed source excerpts
in evidence.json on every invocation. It checks exact reproduction of the
single hunk in dir.rs and relies on the evaluator for fresh tree assembly
and the common gate. It ignores commit descriptions and history. This
textual check can flag harmless refactors and miss effects through untracked
dependencies. Any changed or missing witness triggers review. Only refresh
the evidence with record.py after personally checking the properties and
updating the policy if the edit or proof changes.

Setup checked acceptance on the initial pair and an in-memory comment edit.
In-memory changes to probe coverage, resolution, the existence test, empty
matching and the proposed edit all requested review. No Rust edits or Cargo
runs. Setup used 9 tool calls including writing this record.
