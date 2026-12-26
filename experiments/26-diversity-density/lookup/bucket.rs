const K: usize = 1;
const ALT: bool = false;
pub type Index<'a> = Vec<Vec<(u32, u32)>>;
fn bucket(k: u32) -> usize {
    (if ALT { k >> 3 } else { k }) as usize % (512 * K)
}
pub fn build(rows: &[(u32, u32)]) -> Index<'_> {
    let mut x = vec![vec![]; 512 * K];
    for &r in rows {
        x[bucket(r.0)].push(r);
    }
    x
}
pub fn query(idx: &Index<'_>, keys: &[u32]) -> Vec<u64> {
    keys.iter()
        .map(|&k| {
            idx[bucket(k)]
                .iter()
                .rev()
                .find(|r| r.0 == k)
                .map_or(0, |x| x.1 as u64 + 1)
        })
        .collect()
}
