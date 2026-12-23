#[inline]
pub fn sum_words(words: &[u64]) -> u64 {
    let mut sum = 0u64;
    for &word in words {
        sum = sum.wrapping_add(word);
    }
    sum
}
