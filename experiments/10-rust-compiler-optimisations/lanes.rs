#[inline]
pub fn sum_words(words: &[u64]) -> u64 {
    // Same four independent sums as two pairs of u64 lanes.
    let (groups, tail) = words.as_chunks::<4>();
    let mut sums = [0u64; 4];
    for group in groups {
        for i in 0..4 {
            sums[i] = sums[i].wrapping_add(group[i]);
        }
    }
    let [a, b, c, d] = sums;
    let pair = a.wrapping_add(c).wrapping_add(b.wrapping_add(d));
    tail.iter().copied().fold(pair, u64::wrapping_add)
}
