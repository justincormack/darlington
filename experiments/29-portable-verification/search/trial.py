"""One candidate. All source and theorem checks repeated from scratch."""

from pathlib import Path
import json, os, re, resource, subprocess, sys, time
from bench27 import run, link, sha, validate, sample, times
from compiler import compile_ir

SOURCE = {"rs": "kernel.rs", "s": "edit.s", "ll": "edit.ll"}
FULL = "rustc"


def digest(d, n):
    return sha((d / n).read_bytes())


def compile_worker(d, kind, seq, src, arm):
    if arm == "A" and (kind != "rs" or seq != FULL):
        raise ValueError("A: Rust full only")
    if re.search(
        r"\b(?:asm|global_asm|include|include_bytes|include_str)\b|\.incbin|\.include",
        src,
    ):
        raise ValueError("unsupported directive")
    if not re.fullmatch(r"(?:default<O3>|[a-z0-9(),-])+", seq):
        raise ValueError("pipeline syntax")
    if kind == "s":
        if seq != FULL:
            raise ValueError("no opt passes on assembly")
        cmd = ["cc", "-march=x86-64-v3", "-c", "edit.s", "-o", "kernel.o"]
        run(d, *cmd)
        (d / "disassembly.txt").write_text(
            run(d, "objdump", "-dr", "-Mintel", "kernel.o")
        )
        return [cmd]
    if kind == "ll" and seq == FULL:
        raise ValueError("supply opt sequence for ll")
    return compile_ir(d, kind, seq, "native" if seq == FULL else "")


def theorem(d, body):
    if not body.strip():
        raise ValueError("no proof.txt tactics yet")
    if re.search(
        r"\b(sorry|admit|axiom|native_decide|set_option|unsafe|run_tac|theorem|def|end|lemma|macro|syntax|elab|opaque|import|initialize|example)\b|#",
        body,
    ):
        raise ValueError(
            "only tactics; no placeholders, declarations, native_decide or commands"
        )
    src = (
        (d / "Goal.lean")
        .read_text()
        .replace("-- PROOF", "\n".join("  " + l for l in body.splitlines()))
    )
    (d / "Check.lean").write_text(src)
    result = run(d, "lean", "Check.lean")
    ax = re.search(r"'Models27.delivery' depends on axioms: \[([^\]]*)\]", result)
    if not ax or set(ax[1].split(", ")) - {"propext", "Classical.choice", "Quot.sound"}:
        raise ValueError("axiom policy")
    return ax[1], json.loads(result[ax.end() :])


def cpu():
    return sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])


def trial(d, kind="rs", seq=FULL, pad=0):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    origin = float((d / "origin").read_text())
    t, arm, seed = json.loads((d / "job").read_text())
    src = (d / SOURCE[kind]).read_text()
    proof = (d / "proof.txt").read_text() if (d / "proof.txt").exists() else ""
    a = dict(
        start=time.monotonic() - origin,
        kind=kind,
        seq=seq,
        src=src,
        proof=proof,
        ok=False,
        tested=False,
        timing=[],
    )

    def timed(name, fn):
        now, c = time.monotonic(), cpu()
        try:
            return fn()
        finally:
            a["timing"].append((name, time.monotonic() - now, cpu() - c))

    try:
        a["commands"] = timed("compile", lambda: compile_worker(d, kind, seq, src, arm))
        a["obj"] = digest(d, "kernel.o")
        if kind != "s" and seq != FULL:
            a["bc"] = digest(d, "final.bc")
            a["input"] = digest(d, "input.bc" if kind == "rs" else "edit.ll")
        if any(
            x.split()[-1] != "_GLOBAL_OFFSET_TABLE_"
            for x in run(d, "nm", "-u", "kernel.o").splitlines()
        ):
            raise ValueError("external dependencies unsupported")
        timed("link", lambda: link(d, pad))
        a["binary"] = digest(d, "program")
        timed("oracle", lambda: validate(d, seed))
        a["rows"] = timed("public", lambda: sample(d, seed, 9))
        a["ns"] = times(a["rows"])
        a["tested"] = True
        print("ns", a["ns"])
        if (d / "goal.txt").exists():
            ref = json.loads((d / "goal.txt").read_text())
            a["score"] = max(x / y for x, y in zip(a["ns"], ref))
            print("max ratio", round(a["score"], 4))
        a["axioms"], expected = timed("Lean", lambda: theorem(d, proof))
        a["proofProgram"] = digest(d, "Check.lean")
        raw = timed("local", lambda: run(d, "./program", "witness", str(seed)))
        actual = (
            [[int(i) for i in l.split()] for l in raw.splitlines()]
            if t == "compact"
            else list(map(int, raw.splitlines()))
        )
        if actual != expected:
            if arm == "C":
                from reuse import local_diff

                print(local_diff(t, actual, expected))
            raise ValueError("local model mismatch")
        a["witness"] = sha(raw.encode())
        a["ok"] = True
    except (ValueError, subprocess.TimeoutExpired) as e:
        print(e)
        a["error"] = str(e)
    a["end"] = time.monotonic() - origin
    print("eligible", a["ok"], "elapsed", round(a["end"], 2))
    with (d / "attempts").open("a") as f:
        print(json.dumps(a), file=f)
    return a


if __name__ == "__main__":
    trial(Path("."), *sys.argv[1:])
