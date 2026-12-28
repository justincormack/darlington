# Experiment 37 independent source review

Started 2026-12-28 16:36:39 UTC. Reviewed all four `workers/*cp3.patch` files against upstream redb, the registration and client packet. Cross-checked earlier patch deltas, including the A1 first checkpoint. No scores, worker logs, builds or measurements informed this review.

**No disqualifying defect found by inspection.** Changes stay within redb source and added unit tests. No change to storage format, public signatures, cache settings, commit policy or client. Acceptance still depends on the registered checks and finalist test runs.

## Search and routing

All four use the existing key section offsets and `K::compare`. Fixed-width separators are unshortened by `branch_separator`. Variable-width search is unchanged. With unique ordered keys, A1, A2 and B1 narrow to the last key at or below the query, defaulting to index zero, then advance only for strict greater-than. B2 narrows the set of insertion positions directly, advancing past a separator only for strict greater-than. Both rules route equality left, permit the rightmost child and handle empty input. Rounding the remaining size up keeps the answer in the window even for odd counts.

The new helper tests cover small sizes, gaps, hits and zero width. They do not exercise actual page offsets or custom orders. Check a reverse-order fixed key across splits, equal separator lookups and deletes, and inline multimap values. Losing early equality exits can cost extra comparisons for expensive keys.

## Other changes and focused checks

- **A1** adds inlining directives outside search. Cursor traversal and error handling are unchanged.
- **A2, B1 and B2** move an owned descended leaf into the point-read guard and still clone a borrowed root leaf. This keeps one live page reference and balances debug page accounting. Check retained guards across snapshot updates for both tree depths.
- **A2** skips range preparation only with one active side and the opposite side uninitialized. Upstream returns true there without normalizing either cursor. Bound checks, two-sided gap normalization and error latching remain. Exercise alternating ends at a leaf boundary, excluded bounds and a failed page fetch followed by reverse iteration.
- **B1** otherwise changes inlining, including guard destruction and range wrappers. The deletion logic is unchanged.
- **B2** adds one heap allocation per deferred in-place removal. The box owns the mutable page until guard drop, which still removes the entry before releasing the page. Check old-value access, drop, abort and commit/reopen on dirty leaves. The cache miss helper starts after both lock scopes and retains the original hint and slot. Buffered reads after non-durable commits and eviction under pressure deserve separate coverage beyond the immediate-commit traces.

All four use forced inlining. Check code size and upstream Clippy compatibility before wider adoption given the crate's pedantic lint policy.

Finished 2026-12-28 16:38:04 UTC.
