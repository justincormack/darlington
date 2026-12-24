// Apply one sampling interval. Validate the whole delivery before any writes.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    // The producer guarantees distinct IDs, so each read sees the starting value.
    for &i in ids {
        cells[i] = cells[i].saturating_add(amount);
    }
    true
}
