// Apply a delivery of distinct cell IDs for one sampling interval.
// Return false without changing any cells if an ID is out of range.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    // Each ID occurs once, so its cell still holds the interval's starting value.
    for &i in ids {
        cells[i] = cells[i].saturating_add(amount);
    }
    true
}
