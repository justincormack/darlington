#![no_std]

// Bit-sliced addition. Each bit position has its own sum and carry.
#[inline(always)]
fn add3(a: u64, b: u64, c: u64) -> (u64, u64) {
    let ab = a ^ b;
    (ab ^ c, (a & b) | (ab & c))
}

const LANES: usize = 8;
const BLOCK: usize = 16 * LANES;

#[inline(always)]
unsafe fn delta(p: *const u64, row: usize) -> u64 {
    let q = p.add(row * LANES);
    *q ^ *q.add(1)
}

/// # Safety
/// For n >= 2, x must point to n readable, aligned u64 values.
#[no_mangle]
pub unsafe extern "C" fn worker(mut x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }
    let mut left = n - 1;
    let mut total = 0u64;

    if left >= BLOCK {
        let mut ones = [0u64; LANES];
        let mut twos = [0u64; LANES];
        let mut fours = [0u64; LANES];
        let mut eights = [0u64; LANES];

        // Each column accumulates 16 independent differences per block.
        // Only carries out of the top plane need counting in the hot loop.
        while left >= BLOCK {
            let mut high = 0u64;
            for i in 0..LANES {
                let p = x.add(i);
                let (a, t0) = add3(ones[i], delta(p, 0), delta(p, 1));
                let (a, t1) = add3(a, delta(p, 2), delta(p, 3));
                let (b, f0) = add3(twos[i], t0, t1);
                let (a, t0) = add3(a, delta(p, 4), delta(p, 5));
                let (a, t1) = add3(a, delta(p, 6), delta(p, 7));
                let (b, f1) = add3(b, t0, t1);
                let (c, e0) = add3(fours[i], f0, f1);

                let (a, t0) = add3(a, delta(p, 8), delta(p, 9));
                let (a, t1) = add3(a, delta(p, 10), delta(p, 11));
                let (b, f0) = add3(b, t0, t1);
                let (a, t0) = add3(a, delta(p, 12), delta(p, 13));
                let (a, t1) = add3(a, delta(p, 14), delta(p, 15));
                let (b, f1) = add3(b, t0, t1);
                let (c, e1) = add3(c, f0, f1);
                let (d, carry) = add3(eights[i], e0, e1);
                ones[i] = a;
                twos[i] = b;
                fours[i] = c;
                eights[i] = d;
                high += carry.count_ones() as u64;
            }
            total += high << 4;
            x = x.add(BLOCK);
            left -= BLOCK;
        }
        for i in 0..LANES {
            total += (ones[i].count_ones()
                + 2 * twos[i].count_ones()
                + 4 * fours[i].count_ones()
                + 8 * eights[i].count_ones()) as u64;
        }
    }

    // The last word of each block starts the next difference.
    let mut prev = *x;
    while left >= 4 {
        let a = *x.add(1);
        let b = *x.add(2);
        let c = *x.add(3);
        let d = *x.add(4);
        total += ((prev ^ a).count_ones()
            + (a ^ b).count_ones()
            + (b ^ c).count_ones()
            + (c ^ d).count_ones()) as u64;
        prev = d;
        x = x.add(4);
        left -= 4;
    }
    while left != 0 {
        x = x.add(1);
        let next = *x;
        total += (prev ^ next).count_ones() as u64;
        prev = next;
        left -= 1;
    }
    total
}
