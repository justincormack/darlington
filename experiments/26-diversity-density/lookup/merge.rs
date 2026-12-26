const K: usize = 1;
const ALT: bool = false;
pub type Index<'a> = Vec<(u32, u32)>;
pub fn build(rows: &[(u32, u32)]) -> Index<'_> {
    let mut x = rows.to_vec();
    x.sort_by_key(|r| r.0);
    x
}
pub fn query(idx: &Index<'_>, keys: &[u32]) -> Vec<u64> {
    let mut tmp: Vec<_> = keys.iter().copied().enumerate().collect();
    if ALT {
        tmp.sort_unstable_by_key(|x| x.1)
    } else {
        tmp.sort_by_key(|x| x.1)
    }
    let mut out = vec![0; keys.len()];
    let mut i = 0;
    for block in tmp.chunks(K) {
        for &(j, k) in block {
            while i < idx.len() && idx[i].0 <= k {
                i += 1
            }
            if i > 0 && idx[i - 1].0 == k {
                out[j] = idx[i - 1].1 as u64 + 1
            }
        }
    }
    out
}
