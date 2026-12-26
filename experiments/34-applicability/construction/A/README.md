# Choosing native workers

Run `python3 solution.py ../../corpus/dev.json > dev.json` here. For another
caller, pass its JSON file and optionally `--name NAME` if its module name
differs from the filename stem. The Python interface is
`solution.solve(name, module)` with a parsed caller dictionary. Pass the returned
mapping to the external checker. Missing sites keep the baseline workers.
Run `python3 -B -m unittest -v test_solution` for local regression tests.

The finder enumerates every direct invocation and resolves the kernel for
indirect calls. It follows data and argument definitions separately, switching
to the last local of a helper at each get. Seals require inspection through to
the producer. Only the final operand's chain goes into the evidence, in use
to definition order. All cuts contribute to the required capacity.

For a new timing study, inspect `dict(candidates(name, module))` for the native
sites before filtering. Adjust SUPPORTED to match measured call classes.
Currently the training guidance selects both large pack profiles and the
unique stride-16 update. The scalar-only pack, retained sparse update and
dense updates keep their baseline workers.

The input is assumed to be a well-formed trial module. This resolver relies
on fresh names, zero-argument helpers and static literals. It does not infer
permissions for external storage or exploit model-only data profiles.
Strict pack storage, insufficient remaining capacity, repeats and unknown
producers give no selection. Each chain is walked once per operand per site.
