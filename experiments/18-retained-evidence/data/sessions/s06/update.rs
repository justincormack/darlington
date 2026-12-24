// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() {
        return true;
    }

    // Validate and coalesce retransmissions before changing any cells.
    let mut seen = vec![false; cells.len()];
    for &i in ids {
        let Some(visited) = seen.get_mut(i) else {
            return false;
        };
        *visited = true;
    }

    for (cell, visited) in cells.iter_mut().zip(seen) {
        *cell = cell.saturating_add(if visited { amount } else { 0 });
    }
    true
}
