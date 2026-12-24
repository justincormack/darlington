// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() || amount == 0 {
        return ids.iter().all(|&i| i < cells.len());
    }

    // Mark retries identically and leave cells untouched until all IDs are valid.
    let mut seen = vec![false; cells.len()];
    for &i in ids {
        let Some(mark) = seen.get_mut(i) else {
            return false;
        };
        *mark = true;
    }

    // Dense deliveries benefit from a sequential pass over the cells.
    for (cell, visited) in cells.iter_mut().zip(seen) {
        *cell = cell.saturating_add(if visited { amount } else { 0 });
    }
    true
}
