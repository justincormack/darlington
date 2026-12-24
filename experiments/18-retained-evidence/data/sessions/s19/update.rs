// Apply one sampling interval. A bad delivery leaves all cells unchanged.
pub fn apply(cells: &mut [u64], ids: &[usize], amounts: &[u64]) -> bool {
    if ids.len() != amounts.len() {
        return false;
    }

    // Stage each result against the interval's starting value. Writing in
    // delivery order then makes the last reading for each cell win.
    let mut results = Vec::with_capacity(ids.len());
    for (&id, &amount) in ids.iter().zip(amounts) {
        let Some(&start) = cells.get(id) else {
            return false;
        };
        results.push(start.saturating_add(amount));
    }
    for (&id, result) in ids.iter().zip(results) {
        cells[id] = result;
    }
    true
}
