"""Cross-check the data joins and campaign caps, independently of the figure scripts."""

from analysis import *


def check():
    live_records = [read(p) for p in sorted((DATA / "live").glob("*.gz"))]
    assert len(live_records) == len({r["thread"] for r in live_records}) == 42
    replay = read(DATA / "replay.json.gz")
    for r in live_records:
        assert not r["changed"]
        for a in r["attempts"]:
            assert a["source"] == sha(a["src"])
            if "build" in a:
                assert a["build"]["source"] == a["source"]
                assert a["build"]["binary"] in replay
    for t, s, o, seeds, screen in all_jobs():
        item = training(t, s, o)
        assert s == item["src"] and sha(s) == item["build"]["source"]
        assert all(str(i) in item["runs"] for i in seeds)
        if screen:
            assert item["repeat"]["binary"] == item["build"]["binary"]
    sources = read(DATA / "frozen.json.gz")
    for k, s in sources.items():
        r = outcome(k)
        assert code_id(r["task"], s) == k
        if "error" in r:
            continue
        assert r["build"]["source"] == sha(s)
        assert len(r["peakExtra"]) in (11, 33)
        assert max(r["peakExtra"]) <= 64 * 1024 * 1024
        for i in CONF + RES:
            assert len(r["runs"][str(i)]["rows"]) == 48
    choices = {
        (r["task"], r["block"], r["arm"]): r["trace"]
        for r in read(DATA / "choices.json.gz")
    }
    deliveries = records(DATA / "delivery.csv")
    assert len(deliveries) == len(POLICIES) * 6 * 4
    for r in deliveries:
        opts = choices[r["task"], int(r["block"]), r["arm"]]
        selected = best(opts, int(r["horizon"]))
        assert selected["id"] == r["id"] and selected["action"] == r["action"]
        assert r["reference"] == ref(r["task"])
        assert int(r["valid"]) == int("error" not in outcome(r["id"]))
    for t, b in blocks():
        assert read(DATA / "portfolios.json.gz")[personal(t, b)] == portfolio(t, b)
        for a in ["local", "open"]:
            r = getlive(t, a, b)
            assert all(
                r["initial"][p["file"]] == sha(p["src"]) for p in portfolio(t, b)
            )
    print(
        "Verified",
        len(live_records),
        "sessions,",
        len(sources),
        "external checks and",
        len(deliveries),
        "nominations",
    )


if __name__ == "__main__":
    check()
