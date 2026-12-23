include!("../abi.rs");

#[test]
fn valid_calls() {
    let words = [u64::MAX, 2, 3, 4, 5];
    let mut bytes = vec![0];
    bytes.extend(words.iter().flat_map(|x| x.to_le_bytes()));
    for n in 0..=words.len() {
        let expected = reduction::sum_words(&words[..n]);
        // Both vectors outlive these calls. Exercise the unaligned byte path.
        unsafe {
            assert_eq!(rust_words(words.as_ptr().cast(), n), expected);
            assert_eq!(rust_bytes(bytes[1..].as_ptr(), n), expected);
        }
    }
}
