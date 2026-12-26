import json
import time
from pathlib import Path

start = time.process_time()
initial = json.loads(Path("initial.json").read_text())
found = []
selected = {}
for module in ("east", "north", "west", "south"):
    funcs = json.loads(Path(f"../../corpus/{module}.json").read_text())
    bindings = {f: {n: (op, args) for n, op, *args in stmts}
                for f, stmts in funcs.items()}

    def trace(f, n):
        path = []
        offset = 0
        while True:
            path.append(f"{f}.{n}")
            op, args = bindings[f][n]
            if op in ("seal", "id"):
                n = args[0]
            elif op == "get":
                f = args[0]
                n = funcs[f][-1][0]
            elif op == "cut":
                assert args[1] >= 0
                offset += args[1]
                n = args[0]
            else:
                return op, args, path, offset

    for f, stmts in funcs.items():
        for n, op, *args in stmts:
            if op == "call":
                kind, [op], _, _ = trace(f, args[0])
                assert kind == "kernel"
            if op not in ("pack", "update"):
                continue
            kind, [profile], _, _ = trace(f, args[-2])
            assert kind == "data"
            site = f"{module}.{f}.{n}"
            if profile != 0 and (op, profile) != ("pack", 2):
                print("baseline by profile", site, op, profile)
                continue
            found.append(site)
            kind, params, path, offset = trace(f, args[-1])
            if op == "pack":
                safe = kind == "arena" and params[0] - offset >= 32799 and params[1] == 1
            else:
                safe = kind == "stride" and params == [16] and offset == 0
            print(site, safe, kind, params, offset, path)
            if safe:
                selected[site] = [op, profile, path]
assert sorted(initial) == sorted(found)
with open("final.json", "x") as fp:
    json.dump(selected, fp, indent=2)
    fp.write("\n")
print("CPU", time.process_time()-start)
