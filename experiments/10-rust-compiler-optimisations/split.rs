// Both fragments must pass before allocating marks or mutating cells.
fn apply_words(cells: &mut [u64], [first, second]: [Words<'_>; 2]) -> bool {
    let valid = |words: Words<'_>| {
        words.iter().all(|&word| {
            let i = u32::from_le_bytes(word) as usize;
            i < cells.len()
        })
    };
    if !valid(first) || !valid(second) {
        return false;
    }
    if first.is_empty() && second.is_empty() {
        return true;
    }
    let mut seen = vec![false; cells.len()];
    let mut visit = |words: Words<'_>| {
        for &word in words {
            let i = u32::from_le_bytes(word) as usize;
            if !seen[i] {
                cells[i] = cells[i].saturating_add(1);
                seen[i] = true;
            }
        }
    };
    visit(first);
    visit(second);
    true
}
