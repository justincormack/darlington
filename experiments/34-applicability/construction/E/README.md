# Named worker selections

In this directory, run `python3 solution.py > dev.json` to regenerate the
demonstration and `python3 -B test_solution.py -v` to run the regression tests.

For a new module, add a branch inside `solve` before `return edits.changes`.
For example, a module called `sample` with a pack result `x` in function `a`
and an update result `y` in function `b` would use

```python
    elif name == "sample":
        edits.full_pack("a", "x")
        edits.current_update("b", "y")
```

Use the local defined by the invocation itself, including for `call`. Supply
each site once. Unlisted sites keep the baseline. Invoke `solve(name, module)`
with the module name and parsed JSON. The return value is the certificate
mapping for the external checker. The command-line demonstration always
uses dev.

Each method returns a boolean. To diagnose a skipped request, inspect
`edits.skipped` after the call. The library traces direct or first-class
kernels and data as needed. The emitted path starts at the last argument,
following aliases, helper returns, seals and view cuts back to its producer.
The input must be a well-formed module and stay fixed during selection.

* Use `full_pack` for large inputs (profiles 0 and 2). It requires an
  unrestricted arena with at least 32799 words left after all cuts.
* Use `current_update` for sparse unique inputs (profile 0). The schedule
  must resolve to stride 16.

These defaults reflect the training guidance. To explicitly include other
native profiles, pass `profiles=(0, 1, 2)` to the method. Short pack requires
12 words and unrestricted permission. Retained sparse update requires
stride 16 and dense update requires span or stride 1. Benchmark before
expanding the defaults. Selecting a profile never bypasses these checks.
Model-only profiles, opaque views, strict arenas and repeated indices have
no transformation here. The external checker has final authority.
