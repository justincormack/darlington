excluded = {}


def stricter(key, s):
    if key in ["pipeline-selected-1", "pipeline-banks-1"]:
        return "trailing_zeros" in s
    if key == "pipeline-columns-1":
        return "Vec::with_capacity" not in s
    if key.startswith("pipeline-fused-"):
        return "floor==0" in "".join(s.split())
    if key == "lookup-local-3":
        return "Vec<u16>" in "".join(s.split())
    return False
