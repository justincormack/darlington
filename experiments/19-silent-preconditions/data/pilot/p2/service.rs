pub fn run(cells: &mut [u64], input: &[usize]) {
    // Each index belongs to one parity block, and each set removes duplicates.
    for i in crate::producer::batch(cells.len(), input).flatten() {
        cells[i] = cells[i].saturating_add(1);
    }
}
