use super::Event;
const K: usize = 1;
const ALT: bool = false;
pub fn aggregate(rows: &[Event], floor: u32, mask: u16) -> Vec<(u64, u64)> {
    let mut tmp = Vec::with_capacity(if ALT { rows.len() } else { 0 });
    for block in rows.chunks(K) {
        for e in block {
            if e.score >= floor && e.tags & mask != 0 {
                tmp.push((e.group, e.amount))
            }
        }
    }
    let mut out = vec![(0, 0u64); 1024];
    for &(g, a) in &tmp {
        let x = &mut out[g as usize];
        x.0 += 1;
        x.1 = x.1.wrapping_add(a);
    }
    out
}
