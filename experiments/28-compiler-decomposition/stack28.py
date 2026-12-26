"""After two independent stack failures, isolate the effect of scalar replacement."""

from guards import *


def probe(k):
    for name, tail in [
        ("plain", ""),
        ("sroa", "sroa"),
        (
            "rest",
            "early-cse,instcombine<max-iterations=1;no-verify-fixpoint>,simplifycfg",
        ),
        (
            "cleanup",
            "sroa,early-cse,instcombine<max-iterations=1;no-verify-fixpoint>,simplifycfg",
        ),
    ]:
        p = (
            POL["add-ipa"].replace(",verify", ",function(" + tail + "),verify")
            if tail
            else POL["add-ipa"]
        )
        d = W / "stack" / k / name
        rec = compile_to(k, d, p)
        asm = cmd(d, ["objdump", "-d", "--no-show-raw-insn", "-Mintel", "kernel.o"])
        ir = cmd(d, OPT + ["-S", "B.bc", "-o", "-"])
        rec.update(
            case=k,
            name=name,
            policy=p,
            allocas=ir.split("@work(")[1].split("\n}")[0].count(" alloca "),
            prologue=asm.split("<work>:")[1].splitlines()[:40],
        )
        check(rec["obj"], "bitmap", d)
        rec["guard"] = read(W / "guards" / rec["obj"] / "guard.json")
        print(k, name, rec["allocas"], rec["guard"].get("error", "pass"))
        write(D / "stack" / (k + "-" + name + ".json.gz"), rec)


if __name__ == "__main__":
    pool(probe, [("b2",), ("b3",)])
