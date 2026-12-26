use super::Event;
const K: usize = 1;
const ALT: bool = false;
pub fn aggregate(rows: &[Event], floor: u32, mask: u16) -> Vec<(u64, u64)> {
    let mut buf = vec![(0, 0u64); 2048 * K];
    for (i, e) in rows.iter().enumerate() {
        if if ALT {
            (e.score >= floor) & (e.tags & mask != 0)
        } else {
            e.score >= floor && e.tags & mask != 0
        } {
            let x = &mut buf[i % (2 * K) * 1024 + e.group as usize];
            x.0 += 1;
            x.1 = x.1.wrapping_add(e.amount);
        }
    }
    let mut out = vec![(0, 0u64); 1024];
    for b in buf.chunks(1024) {
        for (x, y) in out.iter_mut().zip(b) {
            x.0 += y.0;
            x.1 = x.1.wrapping_add(y.1);
        }
    }
    out
}
