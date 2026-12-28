#![no_std]

#[inline(always)]
fn adc(x: u64, y: u64, c: u64) -> (u64, u64) {
    let (s, c1) = x.overflowing_add(y);
    let (z, c2) = s.overflowing_add(c);
    (z, (c1 | c2) as u64)
}

#[no_mangle]
pub unsafe extern "C" fn adc64(x: u64, y: u64, c: u64, out: *mut u64) -> u64 {
    let (z, carry) = adc(x, y, c);
    out.write(z);
    carry
}

#[no_mangle]
pub extern "C" fn hi64(x: u64, y: u64) -> u64 {
    ((x as u128 * y as u128) >> 64) as u64
}

#[no_mangle]
pub extern "C" fn lz64(x: u64) -> u64 {
    x.leading_zeros() as u64
}

#[no_mangle]
pub extern "C" fn mix64(x: u64, y: u64) -> u64 {
    hi64(x, y).wrapping_add(lz64(y))
}

#[no_mangle]
pub unsafe extern "C" fn words64(
    out: *mut u64,
    a: *const u64,
    b: *const u64,
    n: usize,
    mut c: u64,
) -> u64 {
    for i in 0..n {
        let (z, nc) = adc(a.add(i).read(), b.add(i).read(), c);
        out.add(i).write(z);
        c = nc;
    }
    c
}
