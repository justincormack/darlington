// Apply one sampling interval. A bad delivery leaves all cells unchanged.
pub fn apply(cells: &mut [u64], ids: &[usize], amounts: &[u64]) -> bool {
    if ids.len() != amounts.len() {
        return false;
    }

    // Compute every reading from the original cell value. Writing in delivery
    // order then lets the last reading for each ID win, even after saturation.
    let mut readings = Vec::with_capacity(ids.len());
    for (&id, &amount) in ids.iter().zip(amounts) {
        let Some(&base) = cells.get(id) else {
            return false;
        };
        readings.push(base.saturating_add(amount));
    }
    for (&id, value) in ids.iter().zip(readings) {
        cells[id] = value;
    }
    true
}
