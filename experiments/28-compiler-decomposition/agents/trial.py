"""Public trial. Uses corresponding tools from rustc's distribution."""

from bench27 import run, link, sha, validate, sample, times
import os, json, statistics, subprocess, time, resource, re, sys
from pathlib import Path

base = "always-inline,function(sroa,instcombine,simplifycfg)"
full = "default<O3>"


def tools(d):
    return Path(run(d, "rustc", "--print", "target-libdir").strip()).parent / "bin"


def compile_ir(d, source="rs", sequence=base, ordinary=""):
    cmd = []

    def do(*args):
        cmd.append([str(x) for x in args])
        run(d, *args)

    rust = "rustc --edition=2021 --crate-type=lib -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 kernel.rs".split()
    b = tools(d)
    if ordinary == "native":
        do(*rust, "--emit=obj", "-o", "kernel.o")
    else:
        if ordinary == "bc":
            do(*rust, "--emit=llvm-bc", "-o", "final.bc")
        else:
            if source == "rs":
                do(*rust, "--emit=llvm-bc", "-Cno-prepopulate-passes", "-o", "input.bc")
            do(
                b / "opt",
                "-mcpu=x86-64-v3",
                "-verify-each",
                "-passes=" + sequence,
                "input.bc" if source == "rs" else "edit.ll",
                "-o",
                "final.bc",
            )
        do(b / "llvm-dis", "final.bc", "-o", "final.ll")
        do(
            b / "llc",
            "-O3",
            "-mcpu=x86-64-v3",
            "-relocation-model=pic",
            "-filetype=obj",
            "final.bc",
            "-o",
            "kernel.o",
        )
    for line in run(d, "nm", "-u", "kernel.o").splitlines():
        if line.split()[-1] not in (
            "memcpy",
            "memset",
            "memmove",
            "_GLOBAL_OFFSET_TABLE_",
        ):
            raise ValueError("undefined " + line)
    obj = run(d, "objdump", "-d", "--no-show-raw-insn", "-Mintel", "kernel.o")
    if re.search(r"\b(?:int|syscall|sysenter|rdtsc|rdtscp|cpuid|xsave|zmm\d+)\b", obj):
        raise ValueError("unsupported instruction")
    if not re.search(r" T work$", run(d, "nm", "-g", "kernel.o"), re.M):
        raise ValueError("missing work")
    (d / "disassembly.txt").write_text(obj)
    return cmd


def trial(d, source="rs", sequence=base):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    origin = float((d / "origin").read_text())
    arm, seed = json.loads((d / "job").read_text())
    code = (d / ("kernel.rs" if source == "rs" else "edit.ll")).read_text()
    a = dict(
        start=time.monotonic() - origin,
        source=source,
        src=code,
        passes=sequence,
        ok=False,
    )
    try:
        if re.search(r"\b(?:asm|global_asm|include|include_bytes|include_str)\b", code):
            raise ValueError("no assembly or includes")
        if arm != "C" and (source != "rs" or sequence != base):
            raise ValueError("source only")
        if source not in ["rs", "ll"]:
            raise ValueError("source rs/ll")
        if not re.fullmatch("[a-z0-9(),-]+", sequence):
            raise ValueError("only explicit pass names")
        names = re.findall("[a-z][a-z0-9-]*", sequence)
        if (
            len(
                [
                    x
                    for x in names
                    if x not in ("function", "loop", "loop-mssa", "module", "cgscc")
                ]
            )
            > 12
        ):
            raise ValueError("12 passes max")
        a["commands"] = compile_ir(d, source, sequence)
        link(d)
        a.update(
            obj=sha((d / "kernel.o").read_bytes()),
            binary=sha((d / "program").read_bytes()),
            built=time.monotonic() - origin,
        )
        validate(d, seed)
        rows = sample(d, seed, 5)
        a.update(
            ok=True,
            rows=rows,
            ns=times(rows),
            score=statistics.geometric_mean(times(rows)),
        )
        print("class ns", a["ns"], "geomean", round(a["score"], 2))
    except (ValueError, subprocess.TimeoutExpired) as e:
        print(e)
        a["error"] = str(e)
    a["end"] = time.monotonic() - origin
    print("elapsed", round(a["end"], 2))
    with (d / "attempts").open("a") as f:
        print(json.dumps(a), file=f)


if __name__ == "__main__":
    trial(Path("."), *sys.argv[1:])
