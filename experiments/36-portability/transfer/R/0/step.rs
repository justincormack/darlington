#![no_std]

#[no_mangle]
pub unsafe extern "C" fn step(d: *mut u64, a: *const u64, b: *const u64, n: usize, m: usize) -> u64 {
    let mut carry = false;
    let mut i = 0;
    while i < (m & !3) {
        let (s0, c0) = (*a.add(i)).carrying_add(*b.add(i), carry);
        *d.add(i) = s0;
        let (s1, c1) = (*a.add(i+1)).carrying_add(*b.add(i+1), c0);
        *d.add(i+1) = s1;
        let (s2, c2) = (*a.add(i+2)).carrying_add(*b.add(i+2), c1);
        *d.add(i+2) = s2;
        let (s3, c3) = (*a.add(i+3)).carrying_add(*b.add(i+3), c2);
        *d.add(i+3) = s3;
        carry = c3;
        i += 4;
    }
    while i < m {
        let (s, c) = (*a.add(i)).carrying_add(*b.add(i), carry);
        *d.add(i) = s;
        carry = c;
        i += 1;
    }
    while i < n {
        let (s, c) = (*a.add(i)).carrying_add(0, carry);
        *d.add(i) = s;
        carry = c;
        i += 1;
    }
    carry as u64
}
