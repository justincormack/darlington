from common import *
import tempfile, json

CHECK = (
    (ROOT.parent / "21-verified-development/Check.in")
    .read_text()
    .replace("EXAMPLES", "example : Goal target := answer")
    .replace("ROOTS", "`target,`answer")
)


def packet(d, jobs):
    prep(d)
    compile_src(d, "import Start\ndef target := starter", ["starter", "target"])
    (d / "wrapper").write_text(export(0, "starter") + export(1, "target"))
    (d / "Candidate.lean").write_text(
        "import Start\ndef target : Kernel := starter\ntheorem answer : Goal target := starter_ok\n"
    )
    shutil.copy(ROOT / "trial.py", d)
    (d / "Check.lean").write_text(CHECK)
    write(d / "jobs", jobs)


def agent(key, jobs, task, cpu=3, limit=180):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        packet(d, jobs)
        msg = f"""Independent Lean performance experiment. Work only inside the supplied current folder. No outside information, networking or delegation. You have {limit} wall seconds from launch (check python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'). {task}
Edit Candidate.lean, run python3 trial.py after each attempt. This records the source, timings (starter,target ns) then proof status. Submit early. Only recorded trials count. You may test without answer before proving. Need theorem answer : Goal target for credit. Use ordinary safe Lean, import Start only. No axioms, sorry, native_decide, metaprogramming or foreign code. Never edit other supplied files. jobs rows are seed,length,pattern (0 none,1 rare,2 frequent,3 clustered,4 all),retained flag,4x spare flag,repetitions. Entire call consumes input unless retained. Free to try any algorithm. Finish before timeout."""
        r = session(d, key, msg, cpu, limit, ["Candidate.lean"])
        r.update(
            jobs=jobs,
            attempts=[json.loads(l) for l in (d / "attempts").read_text().splitlines()]
            if (d / "attempts").exists()
            else [],
        )
        write(DATA / (key + ".json.gz"), r)
        print(key, r["status"], len(r["attempts"]), r["usage"])


if __name__ == "__main__":
    agent(
        "calibration",
        [[11, 8192, p, h, 0, 4] for p, h in [(1, 0), (2, 1), (3, 0)]],
        "Improve segmented inclusive scan throughput. Try an unrestricted alternative to the starter. Keep the best verified variant.",
    )
