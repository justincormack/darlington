// Apply a delivery of cell IDs for one sampling interval.
// Count each ID once. Return false without changing cells for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if ids.is_empty() || amount == 0 {
        return true;
    }

    // Pack the flags to keep the per-interval clearing cost low for sparse visits.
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
