#[no_mangle]
#[target_feature(enable = "popcnt")]
pub unsafe extern "C" fn worker(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let m = n - 1;
    let mut groups = m / 4;
    let mut tail = m % 4;
    let mut p = x;
    let mut prev = *p;
    let mut sum = 0u64;

    while groups != 0 {
        let a = *p.add(1);
        let b = *p.add(2);
        let c = *p.add(3);
        let d = *p.add(4);

        sum += (prev ^ a).count_ones() as u64
            + (a ^ b).count_ones() as u64
            + (b ^ c).count_ones() as u64
            + (c ^ d).count_ones() as u64;

        prev = d;
        p = p.add(4);
        groups -= 1;
    }

    while tail != 0 {
        p = p.add(1);
        let next = *p;
        sum += (prev ^ next).count_ones() as u64;
        prev = next;
        tail -= 1;
    }

    sum
}
