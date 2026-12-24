// Apply one interval's increment to the distinct IDs supplied by the producer.
// Return false without changing any cells if an ID is out of range.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    for &i in ids {
        cells[i] = cells[i].saturating_add(amount);
    }
    true
}
