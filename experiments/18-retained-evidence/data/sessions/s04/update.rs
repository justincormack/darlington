// Apply one sampling interval. Reject bad deliveries without changing any cells.
pub fn apply(cells: &mut [u64], ids: &[usize], amounts: &[u64]) -> bool {
    if ids.len() != amounts.len() || ids.iter().any(|&i| i >= cells.len()) {
        return false;
    }
    if !ids.is_empty() {
        let mut seen = vec![0u64; cells.len().div_ceil(64)];
        // In reverse, the first visit has the latest amount and the cell
        // still holds its value from the start of the interval.
        for (&i, &amount) in ids.iter().zip(amounts).rev() {
            let word = &mut seen[i / 64];
            let bit = 1u64 << (i % 64);
            if *word & bit == 0 {
                cells[i] = cells[i].saturating_add(amount);
                *word |= bit;
            }
        }
    }
    true
}
