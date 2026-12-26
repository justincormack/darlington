# Direct choices for the development callers

Run these commands from this directory.

    python3 solution.py dev ../../corpus/dev.json > dev.json
    python3 -B check_dev.py

Alternatively, import `solve(name, module)` and pass a module name and the parsed JSON object. Pass the returned dictionary to the external checker. A missing key leaves the baseline in place.

## Why these sites

- `divide.c` packs a large mixed input into `divide.a`. Its 33000 unrestricted slots exceed the 32799 maximum. The path is just `divide.a`.
- `scale.c` updates a unique input using `scale.a`. Step 16 generates distinct in-bounds indices. Each current read sees the snapshot value because no earlier step touched that element.
- `measure.c` has strict suffix permission. Mixed data may leave lanes uncommitted. `merge.c` visits zero twice, so a current read would see the previous increment. `load.c` only observes data.

## Maintaining another caller

Each block in `solve` names a specific call, its input and its argument. Copy the relevant block, change the names and check the definitions against the new program. Use `definitions(module, function)` for each function involved. Record the primitive and actual data profile. For a first-class call, also check the kernel definition.

For a view or schedule, start the path at the last operand and list every forwarding local through the producer, qualifying each with its function name. At a helper call continue at the helper's last local. Inspect the underlying definition even across a seal. For a cut, deduct its offset from the remaining room. Check the permission at the original arena. For an update, check distinctness, bounds and the profile's expected schedule.

These two blocks cover direct profile 0 sites only. They do not discover new sites or follow forwarding locals. Changed definitions usually disable the choice. Keep a baseline when evidence is missing or the profile has no demonstrated speed benefit. Test each new choice with a matching positive and a nearby negative before submitting the output for checking.
