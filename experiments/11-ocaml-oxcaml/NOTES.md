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
