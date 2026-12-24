// Apply one sampling interval. Reject a bad delivery without changing any cells.
pub fn apply(cells: &mut [u64], ids: &[usize], amounts: &[u64]) -> bool {
    if ids.len() != amounts.len() || ids.iter().any(|&i| i >= cells.len()) {
        return false;
    }

    // Compute each reading from the interval start, storing only delivered values.
    let readings: Vec<u64> = ids
        .iter()
        .zip(amounts)
        .map(|(&i, &amount)| cells[i].saturating_add(amount))
        .collect();

    // Replay in delivery order so the last reading for each cell wins.
    for (&i, value) in ids.iter().zip(readings) {
        cells[i] = value;
    }
    true
}
