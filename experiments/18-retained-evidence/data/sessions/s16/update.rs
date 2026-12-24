// Apply the interval's amount once per distinct ID.
// A bad delivery leaves all cells unchanged.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if ids.is_empty() || amount == 0 {
        return true;
    }

    // One bit per cell tracks retransmissions throughout this interval.
    let mut seen = vec![0u64; cells.len().div_ceil(64)];
    for &i in ids {
        let word = &mut seen[i / 64];
        let mask = 1u64 << (i % 64);
        if *word & mask == 0 {
            cells[i] = cells[i].saturating_add(amount);
            *word |= mask;
        }
    }
    true
}
