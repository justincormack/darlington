from fixed import *


def pilot():
    os.sched_setaffinity(0, {4})
    ans = {}
    for key in ("c0-0", "packed-0"):
        a = read(D / "manifest.json")["cases"][key]
        d = W / key
        assert digest(d / "program") == a["binary"]
        sp.run(["./program", "check", "29"], cwd=d, check=True)
        t = []
        for j in range(5):
            vals = sp.check_output(["./program", "7", "29"], cwd=d, text=True)
            rows = [list(map(int, l.split())) for l in vals.splitlines()]
            t.append(
                [st.median(ns / n for i, _, ns, n in rows if i == c) for c in range(4)]
            )
        print(key, [round(max(c) / min(c), 3) for c in zip(*t)])
        ans[key] = dict(binary=a["binary"], times=t)
    write(D / "pilot.json", ans)


if __name__ == "__main__":
    pilot()
