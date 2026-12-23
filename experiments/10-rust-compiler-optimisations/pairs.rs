#[cfg(not(all(target_arch = "x86_64", target_feature = "sse2")))]
compile_error!("the pair experiment requires x86-64 with SSE2");

#[inline]
pub fn sum_words(words: &[u64]) -> u64 {
    use std::arch::x86_64::*;
    let (groups, tail) = words.as_chunks::<4>();
    // SAFETY: SSE2 above. Each group contains four initialised words.
    // Both unaligned reads stay within it. The store fills two words.
    let mut lanes = [0u64; 2];
    unsafe {
        let mut a = _mm_setzero_si128();
        let mut b = a;
        for group in groups {
            a = _mm_add_epi64(a, _mm_loadu_si128(group.as_ptr().cast()));
            b = _mm_add_epi64(b, _mm_loadu_si128(group.as_ptr().add(2).cast()));
        }
        _mm_storeu_si128(lanes.as_mut_ptr().cast(), _mm_add_epi64(a, b));
    }
    let sum = lanes[0].wrapping_add(lanes[1]);
    tail.iter().copied().fold(sum, u64::wrapping_add)
}
