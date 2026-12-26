"""C packet construction only. Inherited Models27 lemmas verbatim."""


def helpers(t, source):
    def between(a, b):
        return source[source.index(a) : source.index(b)]

    if t == "bitmap":
        return between("theorem reuse", "end Models27")
    return (
        between("theorem direct_spec", "-- Row index")
        + between("theorem stable", "def total")
        + between("theorem combine", "-- Abstract scratch")
    )


def local_diff(t, actual, expected):
    for i, (x, y) in enumerate(zip(actual, expected)):
        if x != y:
            if t == "compact":
                return f"n={4 if i < 16 else 32} mask={i % 16:04b} got {x} expected {y}"
            for lo in range(65):
                if i < 65 - lo:
                    return f"[{lo},{lo + i}) got {x} expected {y}"
                i -= 65 - lo
    return "witness count mismatch"
