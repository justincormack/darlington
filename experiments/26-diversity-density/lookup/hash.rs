const K: usize = 1;
const ALT: bool = false;
pub type Index<'a> = std::collections::HashMap<u32, u32>;
pub fn build(rows: &[(u32, u32)]) -> Index<'_> {
    let mut x = Index::with_capacity(if ALT { rows.len() } else { 0 });
    for &(k, v) in rows {
        x.insert(k, v);
    }
    x
}
pub fn query(idx: &Index<'_>, keys: &[u32]) -> Vec<u64> {
    let mut out = Vec::with_capacity(keys.len());
    for block in keys.chunks(K) {
        for k in block {
            out.push(idx.get(k).map_or(0, |&v| v as u64 + 1));
        }
    }
    out
}
