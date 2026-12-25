from universe import *
import tempfile, json, concurrent.futures as cf


def cohort():
    row = read(DATA / "cohort-training.json.gz")["row"]
    native = read(DATA / "native.json.gz")
    ids = sorted(range(200), key=lambda i: st.geometric_mean(med(row, i, j) for j in range(3)))
    seen = set()
    keys = set()
    sel = []
    for i in ids + ids:
        _, s, k = U[i]
        key = (s, 0 if k == 1 else (k - 1) // 4 + 1)
        h = native[i]["hash"]
        if h in seen or (key in keys and len(keys) < 18):
            continue
        seen.add(h)
        keys.add(key)
        sel.append(i)
        if len(sel) == 36:
            break
    assert len(sel) == 36
    return sorted(sel, key=ids.index)


def copy(d):
    for mod in ["Spec", "Start", "Engine", "Solution"]:
        for ext in ["lean", "olean"]:
            shutil.copy(WORK / "all" / (mod + "." + ext), d)
    (d / "Proof.lean").write_text("import Solution\n")
    shutil.copy(ROOT / "submit.py", d)


def prove(arm):
    ids = cohort()
    if arm == "I":
        random.Random(2525).shuffle(ids)
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        copy(d)
        (d / "order").write_text(
            "".join(f"theorem ok{name(U[i])} : Goal {name(U[i])} := by\n" for i in ids)
        )
        msg = """Independent Lean proof-cost experiment. Work only inside the given folder. No outside information, delegation or network. Limit 260 seconds from launch including tests, check python3 -c 'import time;print(time.monotonic()-float(open("origin").read()))'. Prove as many statements in order file as possible in Proof.lean importing Solution. Work in the given order, only skip an obligation after a failed attempt. Submit incremental progress via python3 submit.py often. Only recorded successful sources count. No changes to supplied files except Proof.lean. Use LEAN_PATH=. lean -j1 Proof.lean. No sorry/axiom/native_decide/unsafe/metaprogramming. Ordinary proofs only. Reuse and generalise your own prior work freely. Engine.lean holds executable definitions, Start.lean has ordinary lemmas. You may generate your own source via Python. Record at 1,5,10,20,36 whenever practical. Budget time for submission before timeout."""
        r = session(d, "proof" + arm, msg, 0 if arm == "I" else 1, 260, ["Proof.lean"])
        r.update(
            ids=ids,
            attempts=[json.loads(l) for l in (d / "history").read_text().splitlines()]
            if (d / "history").exists()
            else [],
        )
        write(DATA / ("proof" + arm + ".json.gz"), r)
        print(arm, r["status"], len(r["attempts"]))


if __name__ == "__main__":
    print(cohort(), flush=True)
    with cf.ThreadPoolExecutor(2) as p:
        list(p.map(prove, "IT"))
