# C · retained alternatives

I expect to keep both edits while their conditions hold. I have general
knowledge of ripgrep and Rust. I know of no specific later change to either
site. I made this choice from the supplied initial evidence and local source.

For each step, upstream/ is the executable fallback and behaviour reference.
edits/pool.patch and edits/exclude.patch are separate replacements. The parent
reapplies them independently, checks the reference and gates upstream and
ship. A routine retain decision is conditional on those gates. If a property
fails, inspect the current delta and compare with the reference. If the edit
is subsumed or unsafe, use upstream for that site while keeping the other
edit eligible. A failed reference gate requires attribution before treating
it as an edit regression. Keep both the reference and the edit evidence for
later review.

## Conditions and checks

* **Pool.** The set moved into Gitignore determines emptiness. The sole
  scratch access in matched_stripped follows the empty return. The empty
  matcher can therefore hold None. Nonempty sets keep the Arc and pool.
  Preserve the explicit Option type needed for inference. Building still
  reports errors, retains the original root and counts, and builds the same
  set. A new reader, mutated set or observable formatting of the internal
  matcher warrants inspection. Useful comparisons include absent, empty,
  comment-only and mixed valid/invalid ignore files, negation and directories.
* **Exclude.** On a stable Linux tree only a queried NotFound for .git
  justifies omitting the enabled probe. Missing metadata in this branch
  resolves to the literal .git path. The child info/exclude fails the
  existence check, the builder gets no rules and returns an empty matcher
  without an error. Its different root is unobserved by the two consumers,
  which call matched and immediately get None. Unqueried, non-NotFound
  errors, repositories and worktree files keep upstream resolution. Preserve
  .jj detection, ancestor precedence and error handling. Useful comparisons
  include inherited excludes, a real exclude with --no-require-git,
  malformed worktrees, dangling links and inaccessible paths.
* **Scope.** Linux x86-64 CLI results, errors and order under a stable
  filesystem. Source line numbers in debug/trace output move with the
  patches and are excluded by agreement. No claim about concurrent mutation,
  allocation failure or externally inspecting derived Debug output.

policy.py reverses each narrow change in a token comparison against today's
reference and checks the surrounding Rust idioms on every step. It signals
review on drift of the checked assumptions, even with a clean patch apply.
This is a conservative textual check. It can flag harmless rewrites and miss
semantic changes outside the anchors. Always rerun the parent's workspace
library and test gate excluding grep-pcre2 plus the CLI differential against
the same revision. The source checks do not establish semantic equivalence.
On step zero, in-memory mutations of pool polarity, early return, scratch
access, missing flag default, error kind, file existence guard, matcher root
access and empty set construction all triggered review.

## Evidence to carry

The supplied initial validation reports 1,114 passing tests and one ignored,
plus differential checks. Five warm recursive Go searches including empty
matches and printing gave about 2% saved per edit and 3.4% together. I expect
a small benefit where empty rule sets and directories without .git are
common. I expect little benefit in dense rule sets and repository-heavy
layouts. Changes to traversal, allocation, filesystem probes, defaults or
the workload mix lower confidence in timing transfer. Recheck each alternative
against its same-step reference and the pair together before claiming a new
speed estimate. No fresh measurements were made in setup.
