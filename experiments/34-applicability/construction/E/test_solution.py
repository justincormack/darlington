"""Run from construction/E with python3 -B -m unittest test_solution."""
import json
from pathlib import Path
import unittest
from solution import Rewrites, solve


class Trial(unittest.TestCase):
    def test_dev(self):
        dev = json.loads((Path(__file__).resolve().parents[2] / "corpus/dev.json").read_text())
        self.assertEqual(solve("dev", dev), {
            "dev.divide.c": ["pack", 0, ["divide.a"]],
            "dev.scale.c": ["update", 0, ["scale.a"]],
        })
        self.assertEqual(solve("unregistered", dev), {})
        edits = Rewrites("dev", dev)
        self.assertFalse(edits.full_pack("measure", "c"))
        self.assertFalse(edits.current_update("merge", "c"))
        self.assertFalse(edits.current_update("load", "c"))
        self.assertFalse(edits.full_pack("scale", "c"))
        self.assertFalse(edits.full_pack("divide", "missing"))
        self.assertEqual(edits.changes, {})

    def test_view(self):
        module = {
            "h": [["a", "arena", 32809, 1], ["b", "cut", "a", 7], ["c", "seal", "b"]],
            "k": [["a", "kernel", "pack"]],
            "d": [["a", "data", 2], ["b", "id", "a"]],
            "f": [["a", "get", "h"], ["b", "cut", "a", 3], ["c", "id", "b"],
                  ["d", "get", "d"], ["e", "get", "k"], ["i", "id", "e"],
                  ["j", "call", "i", "d", "c"], ["l", "pack", "d", "c"]],
        }
        edits = Rewrites("m", module)
        self.assertTrue(edits.full_pack("f", "j"))
        self.assertEqual(edits.changes, {
            "m.f.j": ["pack", 2, ["f.c", "f.b", "f.a", "h.c", "h.b", "h.a"]]
        })
        module["h"][0][2] -= 1
        self.assertFalse(Rewrites("m", module).full_pack("f", "j"))
        module["h"][0] = ["a", "external"]
        self.assertFalse(Rewrites("m", module).full_pack("f", "j"))

    def test_schedule(self):
        for profile, schedule, expected in [
            (0, ["stride", 16], True), (1, ["stride", 16], True),
            (2, ["stride", 1], True), (2, ["span"], True),
            (0, ["repeat"], False), (0, ["stride", 1], False),
            (2, ["stride", 16], False), (2, ["stride", 0], False),
        ]:
            with self.subTest(profile=profile, schedule=schedule):
                module = {
                    "h": [["s", *schedule], ["u", "seal", "s"]],
                    "f": [["x", "get", "h"], ["y", "data", profile],
                          ["k", "kernel", "update"], ["z", "call", "k", "y", "x"]],
                }
                edits = Rewrites("m", module)
                self.assertEqual(edits.current_update("f", "z"), expected and profile == 0)
                self.assertEqual(edits.current_update("f", "z", profiles=(0, 1, 2)), expected)
                if expected:
                    self.assertEqual(edits.changes["m.f.z"], [
                        "update", profile, ["f.x", "h.u", "h.s"]
                    ])
                else:
                    self.assertEqual(edits.changes, {})

    def test_small_profile(self):
        module = {"f": [["x", "arena", 12, 1], ["y", "data", 1], ["z", "pack", "y", "x"]]}
        edits = Rewrites("m", module)
        self.assertFalse(edits.full_pack("f", "z"))
        self.assertTrue(edits.full_pack("f", "z", profiles=(1,)))
        module["f"][0][-1] = 0
        self.assertFalse(Rewrites("m", module).full_pack("f", "z", profiles=(1,)))


if __name__ == "__main__":
    unittest.main()
