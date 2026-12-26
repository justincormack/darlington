"""Local regression checks for the hand-selected dev sites."""
from copy import deepcopy
import json

from solution import solve

with open("../../corpus/dev.json", encoding="utf-8") as source:
    dev = json.load(source)

expected = {
    "dev.divide.c": ["pack", 0, ["divide.a"]],
    "dev.scale.c": ["update", 0, ["scale.a"]],
}
assert solve("dev", dev) == expected

# If a caller changes, keep the unaffected choice.
for function, replacement in [
    ("divide", dev["measure"]),
    ("scale", dev["merge"]),
    ("scale", dev["load"]),
]:
    changed = dict(dev)
    changed[function] = replacement
    remaining = expected.copy()
    del remaining[f"dev.{function}.c"]
    assert solve("dev", changed) == remaining

edge = deepcopy(dev)
edge["divide"][0][2] = 32799
assert solve("dev", edge) == expected
assert solve("dev", {}) == {}
print("All six local checks passed.")
