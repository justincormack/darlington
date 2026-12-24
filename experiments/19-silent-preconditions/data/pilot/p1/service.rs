use std::collections::HashSet;

pub fn run(cells: &mut [u64], input: &[usize]) {
    // The producer deduplicates positions only within each block.
    let mut seen = HashSet::new();
    for i in crate::producer::batch(cells.len(), input).flatten() {
        if seen.insert(i) {
            cells[i] = cells[i].saturating_add(1);
        }
    }
}
