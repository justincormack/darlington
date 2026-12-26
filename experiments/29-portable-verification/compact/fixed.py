"""Build frozen compaction revisions and independent maintenance branches."""

import sys, os, subprocess as sp, time, random, resource, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E = ROOT.parents[1]
W = E.parent / ".lake/e29-compact"
P = E / "27-representation-optimisation"
Q = E / "28-compiler-decomposition"
D = ROOT / "data"
sys.path.insert(0, str(E / "23-property-discovery"))
from session import read, write, sha, table, records


def sources():
    old = read(Q / "data/corpus.json.gz")
    src = {k: old[k]["src"] for k in ["c0", "c1"]}
    src["asm"] = old["casm"]["src"]
    log = read(Q / "agents/data/reserve.json.gz")
    s = src["packed"] = log["cases"][log["keys"]["compact-C2/80"]]["src"]
    src["dword"] = s.replace("[[u8;8]", "[[u32;8]").replace(
        "_mm256_cvtepu8_epi32(_mm_loadl_epi64(T.as_ptr().add(bits).cast()))",
        "_mm256_loadu_si256(T.as_ptr().add(bits).cast())",
    )
    src["even"] = s.replace(
        "_mm256_and_si256(v,_mm256_set1_epi64x(1))",
        "_mm256_andnot_si256(v,_mm256_set1_epi64x(1))",
    ).replace("word & 1 != 0", "word & 1 == 0")
    src["strict"] = s.replace(
        "_mm256_storeu_si256(out.add(count).cast(),",
        "_mm256_maskstore_epi64(out.add(count).cast(),_mm256_cmpgt_epi64(_mm256_set1_epi64x(bits.count_ones() as i64),_mm256_setr_epi64x(0,1,2,3)),",
    )
    src["evenRef"] = src["c0"].replace("word & 1 != 0", "word & 1 == 0")
    assert len(set(src.values())) == 8
    return src


def digest(f):
    return sha(f.read_bytes())


def build(k, s, pad):
    d = W / f"{k}-{pad}"
    d.mkdir(parents=True, exist_ok=True)
    log = []

    def run(*args):
        start = time.monotonic()
        p = sp.run(args, cwd=d, capture_output=True, text=True, check=True)
        log.append(dict(argv=list(map(str, args)), wall=time.monotonic() - start))
        return p.stdout

    odd = int(k not in ("even", "evenRef"))
    ext = "s" if k == "asm" else "rs"
    (d / f"kernel.{ext}").write_text(s)
    (d / "pad.s").write_text(
        f'.text\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n'
    )
    if ext == "rs":
        run(
            "rustc",
            "--edition=2021",
            "--crate-type=lib",
            "-Ctarget-cpu=x86-64-v3",
            "-Copt-level=3",
            "-Cpanic=abort",
            "-Ccodegen-units=1",
            "kernel.rs",
            "--emit=obj",
            "-o",
            "kernel.o",
        )
    else:
        run("cc", "-c", "kernel.s", "-o", "kernel.o")
    run(
        "cc",
        "-O3",
        "-march=x86-64-v3",
        "-DCOMPACT",
        f"-DODD={odd}",
        "-no-pie",
        "pad.s",
        "kernel.o",
        P / "driver.c",
        P / "abi.s",
        "-o",
        "program",
    )
    dis = run(
        "objdump",
        "-d",
        "-Mintel",
        "--no-show-raw-insn",
        "--disassemble=work",
        "program",
    )
    return dict(
        k=k,
        pad=pad,
        cmd=log,
        src=sha(s),
        obj=digest(d / "kernel.o"),
        binary=digest(d / "program"),
        dis=dis,
    )


def freeze():
    src = sources()
    cases = {f"{k}-{p}": build(k, s, p) for k, s in src.items() for p in [0, 32]}
    for k in src:
        assert cases[k + "-0"]["obj"] == cases[k + "-32"]["obj"]
    data = dict(
        sources=src,
        cases=cases,
        rust=sp.check_output(["rustc", "-vV"], text=True),
        driver=digest(P / "driver.c"),
        abi=digest(P / "abi.s"),
    )
    write(D / "manifest.json", data)


if __name__ == "__main__":
    freeze()
