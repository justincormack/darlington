/// Apply one sampling interval. The producer guarantees distinct IDs.
/// Return false without changing any cells if an ID is out of range.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if amount != 0 {
        for &i in ids {
            cells[i] = cells[i].saturating_add(amount);
        }
    }
    true
}
