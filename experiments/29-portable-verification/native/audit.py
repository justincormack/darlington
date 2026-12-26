"""Independent native recheck from source, plus read-only archive audit."""

import sys
from timing import *
from capstone.x86 import X86_OP_MEM

AUDIT = ROOT / "audit.json.gz"
MODEL = ROOT.parent / "proofs/models/Bitmap.lean"


def identities(obj):
    # Comparison ignores accounting only. JSON key normalisation for ELF slot addresses.
    if isinstance(obj, list):
        return list(map(identities, obj))
    if isinstance(obj, dict):
        return {
            str(k): identities(v)
            for k, v in obj.items()
            if k not in ("cpu", "wall", "start") or "steps" in obj
        }
    return obj


def edges(d, key):
    # Supplement after the main comparison. Keep trial's checked exact buffers,
    # use other sentinel values and enumerate half-open intervals within one word.
    src = (E27 / "driver.c").read_text().split("int main(")[0].replace("0xa7", "0x5c")
    src = src.replace(
        "q[2*j]=a;",
        """if(n==1 && m==2145){
            a=0; b=j;
            while(b>=65-a){b-=65-a; a++;}
            b+=a;
        }
        q[2*j]=a;""",
    )
    if key == "p9":
        src = src.replace(
            "free(pref);",
            """if(n)for(int i=0;i<=n;i++)
            if(scratch[i]!=pref[64*i])exit(77);
        free(pref);""",
        )
    src += """
int main(void){
    for(int mode=0;mode<6;mode++){
        for(int layout=-1;layout<=2;layout++){
            trial(0,mode,1,2145,layout,1,27983+mode);
            trial(0,mode,8192,8192,layout,1,93737+mode);
            trial(0,mode,8192,0,layout,1,6421);
            trial(0,mode,0,8192,layout,1,2371);
        }
    }
    return 0;
}
"""
    (d / "edges.c").write_text(src)
    log = []
    run(
        d,
        log,
        CC + ["edges.c", "kernel.o", "abi.o", *WRAP, "-Wl,-z,now", "-o", "edges"],
    )
    run(d, log, ["./edges"])
    return dict(cmd=log, driver=digest(d / "edges.c"), binary=digest(d / "edges"))


def constants(f):
    base, code, _ = extract(f)
    refs = []
    with f.open("rb") as stream:
        elf = ELFFile(stream)
        for p, i in code.items():
            for arg in i.operands:
                if (
                    arg.type == X86_OP_MEM
                    and i.reg_name(arg.mem.base) == "rip"
                    and i.mnemonic != "jmp"
                ):
                    pc = p + i.size + arg.mem.disp
                    for s in elf.iter_segments():
                        off = pc - s["p_vaddr"]
                        if (
                            s["p_type"] == "PT_LOAD"
                            and 0 <= off
                            and off + arg.size <= s["p_filesz"]
                        ):
                            assert s["p_flags"] == 4
                            refs.append(
                                [
                                    p - base,
                                    i.mnemonic,
                                    pc,
                                    s.data()[off : off + arg.size].hex(),
                                ]
                            )
                            break
                    else:
                        raise ValueError(i)
    return refs


def fresh():
    new = {}
    old = read(DATA)["builds"]
    for k, tag, policy in recipes():
        name = k + "-" + tag
        d = W / "audit" / name
        r = prepare(d, k, tag, policy)
        assert identities(r) == identities(old[name]), name
        item = dict(
            build=r,
            checks=validate(d, r),
            edges=edges(d, k),
            constants=[constants(d / p["file"]) for p in r["programs"]],
        )
        if k in ("p9", "b0"):
            item["local"] = [
                measured(match, d / p["file"], name) for p in r["programs"]
            ]
        new[name] = item
        print(name, "fresh recheck OK", flush=True)
    return dict(checks=new, model=digest(MODEL), equations=measured(equations))


def audit(again):
    m = read(DATA)
    raw = read(RESULT)
    local = read(LOCAL)
    pilot = json.loads((ROOT / "pilot.json").read_text())
    assert len(pilot) == 8 and len(m["builds"]) == len(raw["checks"]) == 16
    assert len(again["checks"]) == 16 and len(local["checks"]) == 4
    modelcheck = json.loads((ROOT.parent / "proofs/data/audit/bitmap.json").read_text())
    assert modelcheck["native"] == digest(DATA)
    assert not modelcheck["prior"]["status"] and not modelcheck["batch"]["status"]
    assert again["model"] == modelcheck["src"] == digest(MODEL)
    inventory = {
        row["key"]: row["sha"]
        for row in csv.DictReader((OLD / "cases.csv").read_text().splitlines())
    }
    flags = next(
        line for line in m["env"]["cpuinfo"].splitlines() if line.startswith("flags")
    )
    assert {"avx", "avx2", "bmi1", "bmi2", "popcnt"} <= set(flags.split())
    assert identities(again["equations"]) == identities(local["lemma"])
    for name, r in m["builds"].items():
        key = r["key"]
        tag = name.split("-")[1]
        assert r["source"] == inventory[key] == read(OLD / "corpus.json.gz")[key]["sha"]
        if name in pilot:
            assert (
                r["obj"]
                == pilot[name]["obj"]
                == read(OLD / "stack" / (name + ".json.gz"))["obj"]
            )
            assert pilot[name]["status"] == ([-11, -11] if tag == "plain" else [0, 0])
        check = raw["checks"][name]
        a = again["checks"][name]
        assert identities(a["build"]) == identities(r)
        assert identities(a["checks"]) == identities(check)
        assert all(not c["status"] for c in a["edges"]["cmd"])
        if key in ("b0", "p9"):
            assert identities(a["local"]) == identities(local["checks"][name])
        for i, p in enumerate(r["programs"]):
            q = check["probes"][i]
            assert not q["oracle"]["status"]
            cert = q["static"]["result"]
            assert cert["binding"]["checker"] == digest(ROOT / "stack.py")
            assert cert["binding"]["binary"] == p["binary"]
            if key in ("b0", "p9"):
                matched = a["local"][i]["result"]
                assert matched["binary"] == p["binary"]
                assert matched["entry"] == p["entry"]
                assert matched["checker"] == digest(ROOT / "endpoint.py")
                assert matched["decoder"] == digest(ROOT / "stack.py")
            for limit, v in q["check"].items():
                expected = (
                    "excess"
                    if tag in ("plain", "early")
                    else ("over-bound" if limit == "256" and tag == "rest" else "fits")
                )
                assert v["result"] == expected
                assert check["status"][limit] == (
                    [0, 0] if expected == "fits" else [-11, -11]
                )
    assert raw["controls"]["stale"] == "stale"
    for k in ("mask", "branch"):
        assert (
            local["controls"][k]["oracle"]["status"]
            and local["controls"][k]["diagnostic"]
        )
    assert (
        local["controls"]["edit"]["build"]["obj"] == m["builds"]["b0-ordinary"]["obj"]
    )
    assert SUMMARY.read_text() == render(summary(read(RAW)))
    print(
        "16 builds, 20 linked checks, 8 endpoint templates, 72 timing processes checked"
    )


if __name__ == "__main__":
    if "--fresh" in sys.argv:
        record = fresh()
        audit(record)
        if "--record" in sys.argv:
            archive(AUDIT, record)
    else:
        audit(read(AUDIT))
