"""Rebuild registered live sources with the original public driver, requiring exact identities."""

from scored import *


def fingerprint(job, cpu):
    t, s, opt, binary = job
    key = binary[:24]
    out = WORK / "fingerprints-v2" / key
    if out.exists():
        return
    d = WORK / f"replay-{cpu}"
    d.mkdir(exist_ok=True, parents=True)
    harness(d, t)
    (d / "candidate.rs").write_text(s)
    b = lab.build(d, opt, cpu)
    if binary == b["binary"]:
        b["graph"] = graph(d)
    write(out, b)


def collect():
    jobs = {}
    for p in sorted((DATA / "live").glob("*.gz")):
        r = read(p)
        for a in r["attempts"]:
            if "build" in a:
                k = a["build"]["binary"]
                jobs[k] = [r["task"], a["src"], a["opt"], k]
    print(len(jobs), "unique linked artifacts", flush=True)
    work(list(jobs.values()), fingerprint)
    write(
        DATA / "replay.json.gz", {k: read(WORK / "fingerprints-v2" / k[:24]) for k in jobs}
    )


if __name__ == "__main__":
    collect()
