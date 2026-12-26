"""Additional diagnostics on the exact compiled objects. No timing or search."""

from hold import *


def inspect():
    os.sched_setaffinity(0, {1})
    for k, x in CASES.items():
        d = root(k)
        prep = read(d / "prep.json")
        log = []
        if x["lang"] == "rs":
            fn = "work" if vec(x["task"]) else "worker"
            args = next(c["argv"] for c in prep["cmd"] if "A.bc" in c["argv"])
            dump = cmd(
                d,
                args[:-1]
                + [
                    "residual.bc",
                    "-Cllvm-args=-print-before-all",
                    "-Cllvm-args=-filter-print-funcs=" + fn,
                ],
                log,
                err=True,
            )
            assert digest(d / "residual.bc") == prep["hash"]["A.bc"]
            headers = [l for l in dump.splitlines() if "*** IR Dump Before" in l]
        else:
            headers = []
        rec = {"residual": headers, "cmd": log, "results": {}}
        for arm in (
            [
                "original",
                "full",
                "min",
                "inline-after",
                "add-ipa",
                "no-vec",
                "no-ipa",
                "no-loop",
            ]
            if k in DEV
            else ["original"]
        ):
            p = loc(k, POL[arm])
            obj = digest(p / "kernel.o")
            assert obj == read(p / "build.json.gz")["obj"]
            s = cmd(
                p, ["objdump", "-d", "--no-show-raw-insn", "-Mintel", "kernel.o"], log
            )
            rel = cmd(p, ["readelf", "-rW", "kernel.o"], log)
            sec = cmd(p, ["readelf", "-SW", "kernel.o"], log)
            rec["results"][arm] = dict(
                obj=obj,
                sections=sec,
                relocations=rel,
                functions=len(re.findall(r"<[^>]+>:", s)),
                relocs=Counter(re.findall(r"R_X86_64_\w+", rel)),
                **{
                    x: s.count("\t" + x)
                    for x in ("call", "vpshufb", "vpaddq", "popcnt")
                },
            )
        write(D / "objects" / (k + ".json.gz"), rec)


def rows():
    for k in CASES:
        r = read(D / "objects" / (k + ".json.gz"))
        for arm, w in r["results"].items():
            yield dict(
                case=k,
                arm=arm,
                object=w["obj"],
                functions=w["functions"],
                calls=w["call"],
                popcnt=w["popcnt"],
                vpshufb=w["vpshufb"],
                vpaddq=w["vpaddq"],
                relocations=sum(w["relocs"].values()),
            )


if __name__ == "__main__":
    if "collect" in sys.argv:
        inspect()
    table(D / "objects.csv", rows())
