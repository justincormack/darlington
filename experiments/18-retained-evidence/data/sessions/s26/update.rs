// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() || amount == 0 {
        return ids.iter().all(|&i| i < cells.len());
    }

    // Mark retransmissions identically and validate before changing any cells.
    let mut seen = vec![false; cells.len()];
    for &i in ids {
        if i >= seen.len() {
            return false;
        }
        seen[i] = true;
    }

    for (cell, visited) in cells.iter_mut().zip(seen) {
        *cell = cell.saturating_add(if visited { amount } else { 0 });
    }
    true
}
