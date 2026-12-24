# Experiment 11 decisions

Use the plan at a771228. Keep all 27 reserved cases out of tuning.
Start with the 5.4.0 family on amd64, default native optimisation,
one domain, safe indexing and the same portable files under both
compilers. The system compiler is a bootstrap check only.

Before inspecting new code, expect Bigarray to pack cells but leave
boxing at opaque boundaries. Expect using a local view to protect
the descriptor more readily than the packet payload. Test whether
the actual storage can cross a consuming API before attributing
uniqueness to a wrapper. Expect the stride-one control and private
mutation to need no extension. Retain the simplest competitive portable
control even where OxCaml can check a stronger resource contract.

## Before opening the 27 reserved cases

Freeze [the seven service builds](data/frozen.csv) with verified hashes.
Keep Bigarray, direct traversal and the Early/Required/Audit policy for A
and B3. Include reusable Required destinations in each arm given the
mixed results. Keep the edited service in A, B3 and C3. The latter
uses a local view and opaque unboxed result with immediate logging.
Compare the identical change of contract. Exclude retained logging
because it adds a new output lifetime. Keep the ordinary consuming
and unique API experiment separate since their text sections matched.

Predict the edited C3 and B3 medians will be within 5% despite fewer
allocations in C3. Expect a mixed change from separating modules,
especially on queries versus heavy external updates. Predict reusable
destinations will help A Required, with uncertain B3 results and no
systematic gain on Early or Audit. Score medians of paired case ratios
and individual >5% losses. Report both time scales. No post-selection.
