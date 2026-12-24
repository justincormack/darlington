/// Apply one interval of distinct cell IDs. An invalid ID rejects the
/// entire delivery without changing any cells.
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
