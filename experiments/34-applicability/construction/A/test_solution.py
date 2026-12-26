"""Run from this directory with python3 -B -m unittest."""
import unittest

from solution import candidates, solve


class TestFinder(unittest.TestCase):
    def test_indirect(self):
        module = {
            "f": [["a", "get", "g"], ["b", "cut", "a", 6], ["c", "id", "b"],
                  ["d", "get", "h"], ["e", "get", "j"],
                  ["l", "call", "e", "d", "c"], ["m", "hash", "d", "c"]],
            "g": [["a", "arena", 32809, 1], ["b", "cut", "a", 4],
                  ["c", "seal", "b"]],
            "h": [["a", "data", 2], ["b", "id", "a"]],
            "j": [["a", "kernel", "pack"], ["b", "id", "a"]],
        }
        self.assertEqual(solve("p", module), {
            "p.f.l": ["pack", 2, ["f.c", "f.b", "f.a", "g.c", "g.b", "g.a"]]
        })
        # One word short, then ample capacity but strict suffix.
        module["g"][0] = ["a", "arena", 32808, 1]
        self.assertEqual(solve("p", module), {})
        module["g"][0] = ["a", "arena", 33000, 0]
        self.assertEqual(solve("p", module), {})

    def test_updates(self):
        module = {
            "f": [["a", "get", "g"], ["b", "data", 0], ["c", "update", "b", "a"],
                  ["d", "repeat"], ["e", "update", "b", "d"],
                  ["h", "data", 1], ["i", "update", "h", "a"],
                  ["j", "data", 2], ["k", "span"], ["l", "update", "j", "k"],
                  ["m", "stride", 1], ["n", "update", "j", "m"],
                  ["o", "update", "b", "m"]],
            "g": [["a", "stride", 16], ["b", "seal", "a"]],
        }
        self.assertEqual(set(dict(candidates("p", module))),
                         {"p.f.c", "p.f.i", "p.f.l", "p.f.n"})
        self.assertEqual(solve("p", module),
                         {"p.f.c": ["update", 0, ["f.a", "g.b", "g.a"]]})

    def test_fallback(self):
        module = {"f": [["a", "data", 1], ["b", "arena", 12, 1],
                        ["c", "pack", "a", "b"], ["d", "external"],
                        ["e", "data", 0], ["f", "pack", "e", "d"],
                        ["g", "data", 4], ["h", "arena", 33000, 1],
                        ["i", "pack", "g", "h"]]}
        self.assertEqual(set(dict(candidates("p", module))), {"p.f.c"})
        self.assertEqual(solve("p", module), {})
