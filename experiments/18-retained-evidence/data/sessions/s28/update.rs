// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() {
        return true;
    }
    if amount == 0 {
        return ids.iter().all(|&i| i < cells.len());
    }

    // Record each ID once and validate the whole delivery before changing cells.
    let mut seen = vec![false; cells.len()];
    for &i in ids {
        let Some(hit) = seen.get_mut(i) else {
            return false;
        };
        *hit = true;
    }

    // Dense deliveries favor a sequential pass over the cells.
    for (cell, &hit) in cells.iter_mut().zip(&seen) {
        *cell = cell.saturating_add(if hit { amount } else { 0 });
    }
    true
}
