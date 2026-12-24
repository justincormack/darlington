// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() || amount == 0 {
        return ids.iter().all(|&i| i < cells.len());
    }

    // Mark visits while validating, leaving cells untouched until all IDs pass.
    let mut seen = vec![false; cells.len()];
    for &i in ids {
        let Some(hit) = seen.get_mut(i) else {
            return false;
        };
        *hit = true;
    }

    // A single sequential pass applies the interval amount once per visited cell.
    for (cell, hit) in cells.iter_mut().zip(seen) {
        *cell = cell.saturating_add(if hit { amount } else { 0 });
    }
    true
}
