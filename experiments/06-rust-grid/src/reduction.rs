#[inline]
pub fn sum_words(words: &[u64]) -> u64 {
    words.iter().copied().fold(0, u64::wrapping_add)
}

#[inline]
pub fn sum_bytes(bytes: &[u8]) -> Option<u64> {
    let (words, tail) = bytes.as_chunks::<8>();
    if !tail.is_empty() {
        return None;
    }
    Some(
        words
            .iter()
            .fold(0u64, |a, &w| a.wrapping_add(u64::from_le_bytes(w))),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn words_and_bytes() {
        let values = [u64::MAX, 1, 9, 0x0123456789abcdef, 0xfeed];
        let mut b = vec![0xff];
        for len in 0..=values.len() {
            let expected = values[..len].iter().map(|&x| x as u128).sum::<u128>() as u64;
            assert_eq!(sum_words(&values[..len]), expected);
            assert_eq!(sum_bytes(&b[1..]), Some(expected));
            if let Some(x) = values.get(len) {
                let start = b.len();
                b.extend(x.to_le_bytes());
                for end in start + 1..start + 8 {
                    assert_eq!(sum_bytes(&b[1..end]), None);
                }
            }
        }
    }
}
