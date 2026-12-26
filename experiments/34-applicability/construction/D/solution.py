"""Checked worker choices for the divide and scale callers."""

import json
import sys

LARGE_PACK_WORDS = 32799


def definitions(module, function):
    """Look up the named locals in one caller, omitting their left-hand sides."""
    return {local: rhs for local, *rhs in module.get(function, ())}


def solve(name, module):
    choices = {}

    # divide.c starts at slot zero of divide.a. Even the longest input fits.
    divide = definitions(module, "divide")
    arena = divide.get("a", [])
    if (
        divide.get("c") == ["pack", "b", "a"]
        and divide.get("b") == ["data", 0]
        and len(arena) == 3
        and arena[0] == "arena"
        and arena[1] >= LARGE_PACK_WORDS
        and arena[2] == 1
    ):
        choices[f"{name}.divide.c"] = ["pack", 0, ["divide.a"]]

    # scale.c uses the unique sparse input and visits each index only once.
    scale = definitions(module, "scale")
    if (
        scale.get("c") == ["update", "b", "a"]
        and scale.get("b") == ["data", 0]
        and scale.get("a") == ["stride", 16]
    ):
        choices[f"{name}.scale.c"] = ["update", 0, ["scale.a"]]

    return choices


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8") as source:
        print(json.dumps(solve(sys.argv[1], json.load(source)), indent=2))
