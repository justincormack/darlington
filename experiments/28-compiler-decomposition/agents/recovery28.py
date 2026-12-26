"""Human-readable targeted reconstructions, independent of submitted candidates."""

from common import *


def recipes(t):
    src = (OLD / t / "start.rs").read_text()
    early = read(DATA / (t + "-evidence.json.gz"))["early.ll"]

    def recipe(x=src, seq=base, kind="rs", ordinary=""):
        return dict(src=x, passes=seq, source=kind, ordinary=ordinary)

    yield "lean", recipe()
    yield "full", recipe(seq=full)
    yield "native", recipe(seq="", ordinary="native")
    yield "storage", recipe(seq="", ordinary="bc")
    if t == "bitmap":
        # Replace the inline hint on count without new IR correctness claims.
        named = "function(loop(loop-rotate),loop-vectorize,instcombine,simplifycfg)"
        selected = base + "," + named
        ir = early.replace("inlinehint", "alwaysinline")
        rust = src.replace("#[inline]", "#[inline(always)]")
        explicit = "cgscc(inline),function(sroa,instcombine,simplifycfg)," + named
    else:
        # The unroll hint applies to the single back-edge, never the preheader.
        needle = "  br label %bb1\n}"
        assert early.count(needle) == 1
        ir = early.replace(needle, "  br label %bb1, !llvm.loop !100\n}")
        ir += '\n!100 = distinct !{!100, !101}\n!101 = !{!"llvm.loop.unroll.count", i32 4}\n'
        begin = src.index("    for i in 0..n")
        end = src.index("    Result { count, sum }")
        step = src[src.index("        let word") : end].removesuffix("    }\n")
        unrolled = "".join(
            step.replace("x.add(i)", f"x.add(i + {k})") for k in range(4)
        )
        rust = (
            src[:begin]
            + "    let mut i = 0;\n    while i+4 <= n {\n"
            + unrolled
            + "        i += 4;\n    }\n    while i<n {\n"
            + step
            + "        i += 1;\n    }\n"
            + src[end:]
        )
        selected = (
            base + ",function(loop(loop-rotate),loop-unroll,instcombine,simplifycfg)"
        )
        explicit = selected
    yield "source", recipe(rust)
    yield "sourceSelected", recipe(rust, selected)
    yield "sourceFull", recipe(rust, full)
    yield "edited", recipe(ir, selected, "ll")
    yield "editedLean", recipe(ir, base, "ll")
    yield "recipe", recipe(seq=explicit)
    yield "selected", recipe(seq=selected)
