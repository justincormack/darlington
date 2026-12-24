// Exercise the exact schedule implementation without a running service.
include!("replay.rs");

fn ids(seed: u64, socket: usize, mode: &str) -> Vec<(u32, usize)> {
    schedule(seed, socket, 128000, 9, mode)
        .into_iter()
        .map(|r| (r.kind, r.key))
        .collect()
}

#[test]
fn preserve_requests_and_dependencies() {
    for seed in 2001..=2009 {
        for c in 0..N {
            let ordinary = ids(seed, c, "ordinary");
            let mut shift = ids(seed, c, "shift");
            let mut even = ids(seed, c, "even");
            let n = 128000 / N;
            assert_eq!(&shift[..4 * n], &ordinary[..4 * n]);
            assert_eq!(&shift[7 * n..], &ordinary[7 * n..]);
            assert_eq!(&even[..n], &ordinary[..n]);
            assert_eq!(shift.len(), n * 10);
            let mut version = 0;
            for i in 0..shift.len() {
                let (kind, key) = shift[i];
                if key >= MUT {
                    assert_eq!(shift[i], even[i]);
                    assert_eq!(shift[i], ordinary[i]);
                    if key == MISS {
                        assert_eq!(kind, 2);
                    } else {
                        if kind == 3 {
                            version = (version + 1) % 256;
                        }
                        assert_eq!(key, MUT + c * 256 + version);
                    }
                }
            }
            shift.sort_unstable();
            even.sort_unstable();
            assert_eq!(shift, even);
        }
    }
}
