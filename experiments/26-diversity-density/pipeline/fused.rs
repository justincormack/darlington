use super::Event;
const K: usize = 1;
const ALT: bool = false;
pub fn aggregate(rows: &[Event], floor: u32, mask: u16) -> Vec<(u64, u64)> {
    let mut out = vec![(0, 0u64); 1024];
    for block in rows.chunks(K) {
        for e in block {
            if if ALT {
                (e.score >= floor) & (e.tags & mask != 0)
            } else {
                e.score >= floor && e.tags & mask != 0
            } {
                let x = &mut out[e.group as usize];
                x.0 += 1;
                x.1 = x.1.wrapping_add(e.amount);
            }
        }
    }
    out
}
