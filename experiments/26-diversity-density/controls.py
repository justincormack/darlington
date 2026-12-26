"""Negative controls for the fingerprint heuristic. Never enter search or evaluation."""

from scored import *


def control():
    stub = """use super::Event;
#[inline(never)] fn combine(r:&Event)->u64 { r.amount.wrapping_add(VALUE) }
pub fn aggregate(rows:&[Event],floor:u32,mask:u16)->Vec<(u64,u64)>{
    let mut v=vec![(0,0);1024];
    for e in rows { v[e.group as usize].1=combine(e); }
    v
}"""

    def test(s):
        with tempfile.TemporaryDirectory() as p:
            d = Path(p)
            harness(d, "pipeline")
            (d / "candidate.rs").write_text(s)
            b = lab.build(d, 3, 0)
            return dict(src=s, build=b, graph=graph(d))

    a = stub.replace("VALUE", "7")
    results = [test(s) for s in [a, a + "\n// no change", stub.replace("VALUE", "8")]]
    x, y, z = [r["graph"] for r in results]
    assert x["hash"] == y["hash"] and x["hash"] != z["hash"]
    print("Same wrapper, different helper?", x["rootHash"] == z["rootHash"])
    write(DATA / "graph-controls.json.gz", results)


if __name__ == "__main__":
    control()
