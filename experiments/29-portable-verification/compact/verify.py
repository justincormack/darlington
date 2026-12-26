"""Cross-check linked block evidence and supplementary caller controls."""

from blocks import *
from copy import deepcopy


def guarded(d, odd):
    # Mirror 28.5 private stack probe while respecting both predicates.
    asm = (
        (P / "abi.s")
        .read_text()
        .replace(
            "    call work",
            """    mov [rip + saved], rsp
    mov rsp, [rip + top]
    call work
    cmp rsp, [rip + top]
    jne .Lbad
    mov rsp, [rip + saved]""",
        )
    )
    driver = (
        (P / "driver.c")
        .read_text()
        .replace(
            "int main(int argc,char **argv){",
            """
void *saved, *top;
int main(int argc,char **argv){
    char *p=mmap(NULL,12288,PROT_NONE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    if(p==MAP_FAILED || sysconf(_SC_PAGESIZE)!=4096 || mprotect(p+4096,4096,PROT_READ|PROT_WRITE))exit(117);
    top=p+8192-(atoi(argv[2])%2)*16;""",
        )
    )
    (d / "probe.s").write_text(asm)
    (d / "probe.c").write_text(driver)
    log = []

    def run(*args):
        start = time.monotonic()
        rc = sp.run(args, cwd=d, timeout=15).returncode
        log.append(
            dict(argv=list(map(str, args)), rc=rc, wall=time.monotonic() - start)
        )
        return rc

    cc = [
        "cc",
        "-O3",
        "-march=x86-64-v3",
        "-DCOMPACT",
        f"-DODD={int(odd)}",
        "-no-pie",
        "kernel.o",
    ]
    assert run(*cc, "probe.s", "probe.c", "-o", "probe") == 0
    assert run(*cc, P / "abi.s", ROOT / "suffix.c", "-o", "suffix") == 0
    for seed in ("1802", "1803"):
        assert run("./program", "check", seed) == run("./probe", "check", seed) == 0
    suffix = run("./suffix")
    return dict(
        cmd=log, suffix=suffix, probe=digest(d / "probe"), guard=digest(d / "suffix")
    )


def verify():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    m = read(D / "manifest.json")
    assert sources() == m["sources"]
    res = {}
    for name, b in m["cases"].items():
        d = W / name
        k = b["k"]
        start = time.monotonic()
        obj = extract((d / "program").read_bytes())
        assert obj["binary"] == b["binary"] and digest(d / "kernel.o") == b["obj"]
        mid = time.monotonic()
        cert = check(obj, k)
        end = time.monotonic()
        g = guarded(d, k not in ("even", "evenRef"))
        assert g["suffix"] == (-11 if k in ("c1", "packed", "dword", "even") else 0)
        res[name] = dict(
            extract_s=mid - start, check_s=end - mid, guard=g, obj=obj, cert=cert
        )
        print(name, len(bytes.fromhex(obj["code"])), g["suffix"], flush=True)
    write(D / "checks.json.gz", res)


if __name__ == "__main__":
    verify()
