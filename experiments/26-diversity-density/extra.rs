// This suffix is compiled into the allocation probe only.
#[cfg(lookup)]
fn extra() {
    for n in [
        13usize,
        255,
        511,
        1023,
        2047,
        2048,
        2049,
        4096,
        65535,
        65536,
        1 << 20,
    ] {
        let mut rows: Vec<_> = (0..n)
            .map(|i| (((i * 256) % 262144) as u32, (i * 19) as u32))
            .collect();
        // Late outliers after a low sample, possible overflow of a compact payload.
        rows[n - 3] = (0, 0);
        rows[n - 2] = (262143, u32::MAX);
        rows[n - 1] = (0, u32::MAX);
        let keys = [0, 1, 256, 65536, 131072, 262143, 262142];
        let q = keys
            .into_iter()
            .cycle()
            .take(if n == 1 << 20 { 1 << 20 } else { 129 })
            .collect();
        check_extra((rows, vec![q]));
    }
}
#[cfg(pipeline)]
fn extra() {
    for n in [9usize, 33, 63, 64, 65, 128, 129, 513, 2047, 65536, 1 << 20] {
        for mode in 0..3 {
            let x = (0..n)
                .map(|i| engine::Event {
                    group: if mode == 0 || i < 64 || i % 103 != 7 {
                        1023
                    } else {
                        (i % 1024) as u16
                    },
                    tags: if mode == 0 || i % 7 != 0 { 0x4000 } else { 0 },
                    score: if mode == 0 { u32::MAX } else { (i % 97) as u32 },
                    amount: u64::MAX - i as u64,
                })
                .collect();
            check_extra((x, [0, 32, 0][mode], [65535, 65535, 0x4000][mode]));
        }
    }
}
fn check_extra(x: Input) {
    let mark = meter::begin();
    let out = worker(&x);
    let bytes = meter::growth(mark);
    assert!(out == expected(&x));
    assert!(bytes <= 64 * 1024 * 1024);
    println!("{bytes}");
}
