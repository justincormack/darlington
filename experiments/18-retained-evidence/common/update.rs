// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize]) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if !ids.is_empty() {
        let mut seen = vec![false; cells.len()];
        for &i in ids {
            if !seen[i] {
                cells[i] = cells[i].saturating_add(1);
                seen[i] = true;
            }
        }
    }
    true
}
