from results25 import *

PORT = [193, 196, 197, 102]


def knowledge(which):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for f in ["Spec", "Start", "Engine", "Family"]:
            shutil.copy(ROOT / (f + ".lean"), d)
        (d / "Portfolio.lean").write_text(
            "import Family\n"
            + source([U[i] for i in PORT]).replace("import Engine", "")
            + "".join(bind(U[i]) for i in PORT)
        )
        if which == "history":
            table(
                d / "history.csv",
                [
                    dict(
                        id=i,
                        worker=NAMES[i],
                        size=NATIVE[i]["size"],
                        **{f"q{q + 1}": round(cost(i, q, 111), 4) for q in range(7)},
                    )
                    for i in IDS
                ],
            )
        msg = """New decision with 90 seconds. Only inspect current folder, no outside data, delegation or network. No benchmarking. Supply predictions in answer.json as {"nominee":"workerName","slow":"workerName","interaction":"why","extension":"description"} using actual names. New workload: retained inputs with 4x spare capacity, all flags true, arrays around 32k words. Which one of the four checked implementations in Portfolio.lean will be fastest? Predict one poor choice among those four. Identify a factor interaction and suggest one specific extension outside the supplied family. Skip avoids rewriting reset words. Direct operates in place and may detach on a retained buffer. Grouped can build fresh output. Prior trials covered long random, short mixed, rare resets, mixed clustered, retained spare rare, random unique, and mostly retained mixed respectively. If present, history.csv gives time ratios vs starter, lower better. Time via python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. Finish before 90 seconds."""
        r = session(d, which, msg, 6 if which == "history" else 7, 90, ["answer.json"])
        write(DATA / (which + ".json.gz"), r)
        print(which, r["elapsed"], r["watched"])


def run_transfer():
    with cf.ThreadPoolExecutor(2) as p:
        list(p.map(knowledge, ["portfolio", "history"]))
    rows = [timed(WORK / "all", IDS, [(32768 + s, 4, 1, 1, 2)], s, 7, 6) for s in [381, 382]]
    write(DATA / "transfer.json.gz", rows)


if __name__ == "__main__":
    run_transfer()
