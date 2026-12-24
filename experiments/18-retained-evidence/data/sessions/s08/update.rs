// Apply a delivery of cell IDs for one sampling interval.
// The receiver can retransmit any sample. Return false for a bad delivery.
pub fn apply(cells: &mut [u64], ids: &[usize], amount: u64) -> bool {
    if ids.is_empty() || amount == 0 {
        return ids.iter().all(|&i| i < cells.len());
    }

    // Collect distinct IDs before changing any cells, so rejection is atomic.
    let mut seen = vec![0u64; cells.len().div_ceil(64)];
    for &i in ids {
        if i >= cells.len() {
            return false;
        }
        seen[i / 64] |= 1 << (i % 64);
    }

    for (chunk, mut mask) in cells.chunks_mut(64).zip(seen) {
        while mask != 0 {
            let cell = &mut chunk[mask.trailing_zeros() as usize];
            *cell = cell.saturating_add(amount);
            mask &= mask - 1; // Clear the lowest set bit.
        }
    }
    true
}
