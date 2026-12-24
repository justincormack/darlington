// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if !ids.is_empty() && amount != 0 {
        // Retransmissions use the same starting value and amount on every visit.
        let start = cells.to_vec();
        for &i in ids {
            cells[i] = start[i].saturating_add(amount);
        }
    }
    true
}
