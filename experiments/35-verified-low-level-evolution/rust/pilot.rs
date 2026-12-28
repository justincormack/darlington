#![no_std]
#![deny(unsafe_code)]

#[inline(never)]
fn add35(f: &[u64; 13]) -> [u64; 4] {
    let (s0, c0) = f[3].overflowing_add(f[6]);
    let (p1, a1) = f[4].overflowing_add(f[7]);
    let (s1, b1) = p1.overflowing_add(c0 as u64);
    let (p2, a2) = f[5].overflowing_add(f[8]);
    let (s2, b2) = p2.overflowing_add((a1 | b1) as u64);
    [s0, s1, s2, (a2 | b2) as u64]
}

#[cfg(not(edited))]
#[inline(never)]
fn len35(s: &[u64; 4]) -> u64 {
    if s[3] != 0 { 4 }
    else if s[2] != 0 { 3 }
    else if s[1] != 0 { 2 }
    else { (s[0] != 0) as u64 }
}

#[cfg(edited)]
#[inline(never)]
fn len35(s: &[u64; 4]) -> u64 {
    let h3 = s[3];
    let h2 = h3 | s[2];
    let h1 = h2 | s[1];
    let h0 = h1 | s[0];
    (h3 != 0) as u64 + (h2 != 0) as u64 + (h1 != 0) as u64 + (h0 != 0) as u64
}

// Only the exported symbol name requires an unsafe-code lint exemption.
#[allow(unsafe_code)]
#[no_mangle]
pub extern "C" fn sum35(f: &mut [u64; 13]) -> u64 {
    if f[0] > 3 || f[1] > 3 || f[2] > 4 { return 255; }
    let s = add35(f);
    let n = len35(&s);
    if n > f[2] { return 254; }
    if n > 0 { f[9] = s[0]; }
    if n > 1 { f[10] = s[1]; }
    if n > 2 { f[11] = s[2]; }
    if n > 3 { f[12] = s[3]; }
    n
}
