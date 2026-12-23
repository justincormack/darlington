fn apply_words(cells: &mut [u64], parts: [Words<'_>; 2]) -> bool {
    let Some(interval) = checked::Interval::new(cells, parts) else {
        return false;
    };
    interval.commit();
    true
}

mod checked {
    use super::Words;

    // Keep the original exclusive slice with the exact immutable input.
    pub(super) struct Interval<'c, 'w> {
        cells: &'c mut [u64],
        parts: [Words<'w>; 2],
    }

    impl<'c, 'w> Interval<'c, 'w> {
        pub(super) fn new(cells: &'c mut [u64], parts: [Words<'w>; 2]) -> Option<Self> {
            let valid = |words: Words<'_>| {
                words.iter().all(|&word| {
                    let i = u32::from_le_bytes(word) as usize;
                    i < cells.len()
                })
            };
            if !valid(parts[0]) || !valid(parts[1]) {
                return None;
            }
            Some(Self { cells, parts })
        }

        pub(super) fn commit(self) {
            let Self { cells, parts: [first, second] } = self;
            if first.is_empty() && second.is_empty() {
                return;
            }
            let mut seen = vec![false; cells.len()];
            let seen = &mut seen[..cells.len()];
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
        }
    }
}
