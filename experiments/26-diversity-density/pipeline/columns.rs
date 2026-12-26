use super::Event;
const K: usize = 1;
const ALT: bool = false;
pub fn aggregate(rows: &[Event], floor: u32, mask: u16) -> Vec<(u64, u64)> {
    let mut out = vec![(0, 0u64); 1024];
    for chunk in rows.chunks(512 * K) {
        let mut keys = Vec::with_capacity(chunk.len());
        let mut vals = Vec::with_capacity(chunk.len());
        for e in chunk {
            keys.push((e.score, e.tags));
            vals.push((e.group, e.amount));
        }
        for (&(s, t), &(g, a)) in keys.iter().zip(&vals) {
            if if ALT {
                (s >= floor) & (t & mask != 0)
            } else {
                s >= floor && t & mask != 0
            } {
                let x = &mut out[g as usize];
                x.0 += 1;
                x.1 = x.1.wrapping_add(a);
            }
        }
    }
    out
}
