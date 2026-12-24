// Apply the last increment for each cell in this sampling interval.
// A bad delivery leaves all cells unchanged.
pub fn apply(cells: &mut [u64], ids: &[usize], amounts: &[u64]) -> bool {
    if ids.len() != amounts.len() || !ids.iter().all(|&i| i < cells.len()) {
        return false;
    }
    if !ids.is_empty() {
        // Walking backwards makes the first visit to each cell its latest reading.
        let mut seen = vec![0u64; cells.len().div_ceil(64)];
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
