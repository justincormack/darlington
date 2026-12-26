const K: usize = 1;
const ALT: bool = false;
pub type Index<'a> = Vec<(u32, u32)>;
pub fn build(rows: &[(u32, u32)]) -> Index<'_> {
    let mut x = rows.to_vec();
    x.sort_by_key(|r| r.0);
    x
}
pub fn query(idx: &Index<'_>, keys: &[u32]) -> Vec<u64> {
    let mut out = Vec::with_capacity(keys.len());
    for block in keys.chunks(K) {
        for &k in block {
            let i = if ALT {
                let (mut l, mut r) = (0, idx.len());
                while l < r {
                    let m = (l + r) / 2;
                    if idx[m].0 <= k {
                        l = m + 1
                    } else {
                        r = m
                    }
                }
                l
            } else {
                idx.partition_point(|e| e.0 <= k)
            };
            out.push(if i > 0 && idx[i - 1].0 == k {
                idx[i - 1].1 as u64 + 1
            } else {
                0
            });
        }
    }
    out
}
