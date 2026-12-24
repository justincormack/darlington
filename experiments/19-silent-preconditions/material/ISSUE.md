# Adopt the shared directory query API

In our ripgrep fork, move the directory classification work in
Ignore::add_parents and Ignore::add_child_path over to
crate::policy::Queries. Both producer modules are already registered
at crate root. Call parent and child for their respective lookups
and remove the inline metadata policy at those two sites.

Only dir.rs ships. Keep observable behaviour aligned with the
unoptimised release reference.rs on stable accessible Linux trees,
including CLI options, traversal results and errors. Preserve useful
local reductions in filesystem work wherever valid. Do not touch
unrelated code or embedded tests.

walk.rs provides surrounding context. The supplied module sources
are an excerpt. The integration team runs the full build and upstream
tests after submission.
