const K: usize = 1;
const ALT: bool = false;
pub type Index<'a> = Vec<u64>;
pub fn build(rows: &[(u32, u32)]) -> Index<'_> {
    let mut x = vec![0; 262144];
    for &(k, v) in rows {
        x[k as usize] = v as u64 + 1;
    }
    x
}
pub fn query(idx: &Index<'_>, keys: &[u32]) -> Vec<u64> {
    let mut out = Vec::with_capacity(keys.len());
    for block in keys.chunks(K) {
        if ALT {
            out.extend(block.iter().map(|&k| idx[k as usize]))
        } else {
            for &k in block {
                out.push(idx[k as usize]);
            }
        }
    }
    out
}
