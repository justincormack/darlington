#[test]
fn offsets_and_tails() {
    let values: Vec<_> = (0..136u64).map(|x| u64::MAX - x * x).collect();
    for offset in 0..8 {
        for n in 0..=128 {
            let words = &values[offset..offset + n];
            let reference = words.iter().map(|&x| x as u128).sum::<u128>() as u64;
            assert_eq!(activity_grid::reduction::sum_words(words), reference);
        }
    }
}
