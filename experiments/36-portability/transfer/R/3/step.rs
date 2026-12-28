#![no_std]

#[no_mangle]
pub unsafe extern "C" fn step(d: *mut u64, a: *const u64, b: *const u64,
                              n: usize, m: usize) -> u64 {
    // n <= 4097, so masking never changes the next index.
    const MASK: usize = (1 << 13) - 1;
    let mut carry = false;
    let mut i = 0;
    while i + 3 < m {
        for j in i..i + 4 {
            let (s, next) = (*a.add(j)).carrying_add(*b.add(j), carry);
            *d.add(j) = s;
            carry = next;
        }
        i = (i + 4) & MASK;
    }
    while i < m {
        let (s, next) = (*a.add(i)).carrying_add(*b.add(i), carry);
        *d.add(i) = s;
        carry = next;
        i = (i + 1) & MASK;
    }
    while i < n {
        let (s, next) = (*a.add(i)).overflowing_add(carry as u64);
        *d.add(i) = s;
        carry = next;
        i = (i + 1) & MASK;
    }
    carry as u64
}
