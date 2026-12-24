// Apply a delivery of cell IDs for one sampling interval.
// Reject a bad delivery before changing any cells, even for a zero increment.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if amount == 0 || ids.is_empty() {
        return true;
    }

    // One bit per cell. Only the first visit reads the interval's starting value.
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
