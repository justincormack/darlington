#![no_std]

#[no_mangle]
pub unsafe extern "C" fn step(d: *mut u64, a: *const u64, b: *const u64, n: usize, m: usize) -> u64 {
    // Both lengths are bounded by 4097.
    let mut i = 0u32;
    let mut carry = false;
    while i < m as u32 {
        let j = i as usize;
        let (sum, next) = (*a.add(j)).carrying_add(*b.add(j), carry);
        *d.add(j) = sum;
        carry = next;
        i += 1;
    }
    while i < n as u32 {
        let j = i as usize;
        let (sum, next) = (*a.add(j)).overflowing_add(carry as u64);
        *d.add(j) = sum;
        carry = next;
        i += 1;
    }
    carry as u64
}
