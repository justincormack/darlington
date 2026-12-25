from campaign import *
import threading


def reveal(d, arm, b, stop):
    rows = read(DATA / f"train{b}.json.gz")
    current = -1
    while not stop.is_set():
        if (d / "origin").exists() and (stamp := (d / "origin").read_text()):
            elapsed = time.monotonic() - float(stamp) + (30 if arm == "B" else 0)
            q = min(6, sum(elapsed >= t for t in DEAD))
            if q > current:
                j = [(110 + b, *r) for r in jobs(q, 110 + b)]
                msg = f"R{q + 1} {DESC[q]} deadline {DEAD[q]} campaign seconds. Workloads {j}\n"
                if arm == "B":
                    msg += "Fastest eligible on training, relative to starter:\n"
                    for i in ranking(rows[q], q)[:6]:
                        msg += f"{quality(rows[q], i):.3f} {NAMES[i]} {NATIVE[i]['size']} bytes\n"
                write(d / "jobs.tmp", j)
                (d / "jobs.tmp").replace(d / "jobs")
                with (d / "requests").open("a") as f:
                    f.write(msg)
                current = q
        stop.wait(0.1)


def launch(j):
    arm, b, cpu = j
    key = f"{arm}{b}"
    debit = 30 if arm == "B" else 0
    limit = 300 - debit
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        if arm == "B":
            copy(d)
            task = """You own the dense search with selective proofs. The fixed measurement policy supplies the leading tested alternatives in requests at each reveal. Certify useful choices individually in Proof.lean importing Solution using theorem okNAME : Goal NAME := ... e.g. okwpostskip1 for wpostskip1. Only these named theorems count. Consult Engine.lean and Start.lean. LEAN_PATH=. lean -j1 Proof.lean. Reuse or automate your own proofs. Submit frequently via python3 submit.py which timestamps Proof.lean. No changes to executable definitions."""
            log, src = "history", "Proof.lean"
        else:
            packet(d, [])
            task = """Unrestricted optimisation. Invent any safe algorithms. Edit Candidate.lean importing Start with def target : Kernel and theorem answer : Goal target. Use python3 trial.py after every change. Only this records tested timings then proof status. Omitting answer allows testing. Reuse your own previous proof design. The command reports per-call ns starter then target on current training. Use the supplied linked.py for size via python3 linked.py after trial."""
            log, src = "attempts", "Candidate.lean"
            helper = (
                (ROOT / "fingerprint.py")
                .read_text()
                .split("def main")[0]
                .replace(
                    "from common import *",
                    """from pathlib import Path
import re,subprocess,hashlib
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def run(d,*a):return subprocess.check_output(a,text=True)""",
                )
            )
            (d / "linked.py").write_text(helper + "\nprint(inspect(Path('.'),2)[1]['size'])")
        msg = f"""Independent sequential verified optimisation session, Lean. Work only inside this packet, no outside information, network or delegation. {task}
Read cat requests for current objective. Jobs are seed,length,pattern (0 none 1 rare 2 frequent 3 clustered),retained,4x input capacity,repetitions. Minimise geometric mean time relative to starter. Same semantics always. New objectives revealed automatically over time. Campaign clock python3 -c 'import time;print(time.monotonic()-float(open("origin").read())+{debit})'. First short checkpoint 70, deadlines {DEAD}. Hard stop at 300 campaign seconds incl all commands. A premeasured verified starter fallback is always available. Your fastest training eligible verified recorded solution to date is nominated automatically at each deadline, even if you exit early. Submit improvements early. Earlier successes always retained. Check requests periodically. You may finish early once satisfied. No sorry/axiom/native_decide/foreign/unsafe/metaprogramming. Only edit your solution and own scratch files. No need to wait if done."""
        stop = threading.Event()
        th = threading.Thread(target=reveal, args=(d, arm, b, stop))
        th.start()
        try:
            r = session(d, key, msg, cpu, limit, [src, "requests"])
        finally:
            stop.set()
            th.join()
        r["attempts"] = (
            [json.loads(l) for l in (d / log).read_text().splitlines()] if (d / log).exists() else []
        )
        write(DATA / (key + ".json.gz"), r)
        print(key, r["status"], len(r["attempts"]), flush=True)


if __name__ == "__main__":
    wave = [("A", 1, 4), ("B", 1, 7), ("B", 2, 2), ("A", 2, 3), ("A", 3, 5), ("B", 3, 6)]
    with cf.ThreadPoolExecutor(6) as p:
        list(p.map(launch, wave))
