// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if ids.is_empty() || amount == 0 {
        return true;
    }

    // Each ID gets one bit for the whole interval, including separated visits.
    let mut seen = vec![0u64; cells.len().div_ceil(64)];
    for &i in ids {
        let word = &mut seen[i / 64];
        let bit = 1u64 << (i % 64);
        if *word & bit == 0 {
            cells[i] = cells[i].saturating_add(amount);
            *word |= bit;
        }
    }
    true
}
