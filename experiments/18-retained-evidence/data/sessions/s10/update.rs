// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if amount == 0 {
        return true;
    }

    // Read only the sampled cells before writing. Retries then store the
    // same result, even when other IDs occur between them.
    let values: Vec<_> = ids.iter().map(|&i| cells[i].saturating_add(amount)).collect();
    for (&i, value) in ids.iter().zip(values) {
        cells[i] = value;
    }
    true
}
