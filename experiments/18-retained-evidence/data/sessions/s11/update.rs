// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if amount == 0 {
        return true;
    }

    // Read only the visited cells before writing, so retransmissions
    // always use the same interval-start value.
    let start: Vec<_> = ids.iter().map(|&i| cells[i]).collect();
    for (&i, value) in ids.iter().zip(start) {
        cells[i] = value.saturating_add(amount);
    }
    true
}
