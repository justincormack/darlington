// Original interval specification, before the current-value optimisation.
// Each reading is relative to the same start of the sampling interval.
// A later write to a position replaces any preceding result.
pub fn apply(cells: &mut [u64], ids: &[usize]) -> bool {
    if ids.iter().any(|&i| i >= cells.len()) {
        return false;
    }
    if !ids.is_empty() {
        let start = cells.to_vec();
        for &i in ids {
            cells[i] = start[i].saturating_add(1);
        }
    }
    true
}
