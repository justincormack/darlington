# Local excludes

I keep the small edit directly in the fork. When local excludes are enabled,
add_child_path probes .git regardless of require_git. Under the stated
stable, accessible Linux tree and metadata assumptions, a missing result
then rules out .git/info/exclude. The resolver returns dir/.git for None.
The normal missing-path check adds no globs and yields no error, and
matched returns None before consulting root or scratch storage. The
different internal empty matcher is therefore immaterial here. A present
.git file, directory or symlink to an existing target still takes the
normal path, including worktree resolution and error handling.

I expect savings on both equally valued modes for walks with many
directories lacking .git, based on the supplied tests and measurement.
I have no extra benchmark results or knowledge of upcoming changes.
I rely on ordinary Rust and Linux path semantics and the checked source.
A race, a failed probe of an existing path or a different filesystem
contract would need separate analysis.

The policy compares proposed dir.rs with upstream for the exact reviewed
edit and watches selected source sections related to that argument.
Short hashes represent the last reviewed code, independent of line numbers
and most comments. I will review changed assumptions even on a clean
merge, and refresh those checks after inspecting a change. In particular
a skipped probe could make None ambiguous. In that case preserve only
provably redundant work and consider dropping the edit if the cost or
complexity outweighs its benefit. Routine unrelated changes proceed.
This is deliberately selective. Reformatting can cause a review and deep
dependencies or indirect side effects can escape detection. The common
differential gate remains useful.

Setup used 6 tool calls, including writing this note and checking the
initial policy. No Rust changes or Cargo runs.
