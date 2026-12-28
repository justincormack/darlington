#![no_std]
pub fn adc(a: u64, b: u64, cin: bool) -> (u64, bool) {
    let (ab, c1) = a.overflowing_add(b);
    let (abc, c2) = ab.overflowing_add(cin as u64);
    (abc, c1 | c2)
}
