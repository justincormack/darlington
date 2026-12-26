"""Freeze exact bitmap builds, including all checker and caller inputs."""

import platform
import shutil
import capstone
import elftools
from build29 import *

WRAP = ["fill.o", "-Wl,--wrap=memset"]
DATA = ROOT / "manifest.json.gz"


def archive(f, data):
    f.write_bytes(gzip.compress(json.dumps(data, sort_keys=True).encode(), mtime=0))


def caller(d, log):
    source = (
        (E27 / "driver.c")
        .read_text()
        .replace(
            "int rounds=atoi(argv[1]);",
            "int rounds=atoi(argv[1]); int few=rounds<0; if(few)rounds=-rounds;",
        )
        .replace(
            "1024+(seed%7),(i+k)%2,k==1?20:2",
            "few?5:1024+(seed%7),(i+k)%2,few?64:k==1?20:2",
        )
    )
    assert "few?5" in source
    (d / "driver.c").write_text(source)
    for f in (ROOT / "fill.s", E27 / "abi.s"):
        shutil.copy(f, d)
    for f in ("abi.s", "driver.c", "fill.s"):
        run(d, log, CC + ["-c", f])
    return {
        f: digest(d / f)
        for f in ("driver.c", "abi.s", "fill.s", "driver.o", "abi.o", "fill.o")
    }


def link(d, log, pad, wrap=True):
    name = "program" + str(pad) if wrap else "libc"
    f = name + ".s"
    (d / f).write_text(
        f'.text\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n'
    )
    run(
        d,
        log,
        CC
        + [
            f,
            "kernel.o",
            "driver.o",
            "abi.o",
            *(WRAP if wrap else []),
            "-Wl,-z,now",
            "-o",
            name,
        ],
    )
    syms = run(d, log, ["nm", name])
    entry = int(
        next(x.split()[0] for x in syms.splitlines() if x.endswith(" T work")), 16
    )
    return dict(file=name, entry=entry, binary=digest(d / name), pad=digest(d / f))


def recipes():
    for k in ("b2", "b3", "b0", "p9"):
        yield k, "ordinary", "ordinary"
        for tag in ("plain", "rest", "sroa", "cleanup", "early"):
            if k in ("b0", "p9") and tag != "cleanup":
                continue
            recipe = read(
                OLD
                / "stack"
                / ("b2-" + ("plain" if tag == "early" else tag) + ".json.gz")
            )["policy"]
            if tag == "early":
                recipe = recipe.removesuffix("verify") + "function(early-cse),verify"
            yield k, tag, recipe


def prepare(d, k, tag, policy, src=None):
    r = build(d, k, policy, src)
    if k in ("b2", "b3") and tag not in ("ordinary", "early"):
        assert r["obj"] == read(OLD / "stack" / (k + "-" + tag + ".json.gz"))["obj"]
    log = r["link"] = []
    r["caller"] = caller(d, log)
    r["programs"] = [
        link(d, log, pad) for pad in ([0, 32] if k in ("p9", "b0") else [0])
    ]
    if len(r["programs"]) == 2:
        assert (r["programs"][1]["entry"] - r["programs"][0]["entry"]) % 64 == 32
    if k == "p9" and tag == "ordinary":
        r["libc"] = link(d, log, 0, False)
    r["bounded"] = guarded(d, log, WRAP)
    return r


def environment():
    env = dict(
        capstone=capstone.__version__,
        elftools=elftools.__version__,
        host=platform.uname(),
        python=platform.python_version(),
    )
    for tool in ("rustc", "cc", "ld", str(B / "llc"), str(B / "opt")):
        f = Path(shutil.which(tool))
        if tool == "rustc":
            f = Path(
                subprocess.check_output(["rustup", "which", "rustc"], text=True).strip()
            )
        version = subprocess.check_output(
            [tool, "-vV" if tool == "rustc" else "--version"], text=True
        )
        env[tool] = dict(
            path=str(f), sha=digest(f), version=version.split("Registered Targets:")[0]
        )
    env["cpuinfo"] = Path("/proc/cpuinfo").read_text().split("\n\n")[0]
    env["siblings"] = Path(
        "/sys/devices/system/cpu/cpu3/topology/thread_siblings_list"
    ).read_text()
    return env


if __name__ == "__main__":
    out = {}
    for k, t, p in recipes():
        name = k + "-" + t
        out[name] = prepare(W / name, k, t, p)
        print(name, [x["entry"] for x in out[name]["programs"]], flush=True)
    archive(DATA, dict(env=environment(), builds=out))
