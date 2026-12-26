#[derive(Clone, Copy)]
#[repr(C)]
pub struct Event {
    pub group: u16,
    pub tags: u16,
    pub score: u32,
    pub amount: u64,
}
#[forbid(unsafe_code)]
mod candidate;

#[cfg(lookup)]
pub type Input = (Vec<(u32, u32)>, Vec<Vec<u32>>);
#[cfg(lookup)]
pub type Output = Vec<Vec<u64>>;
#[cfg(pipeline)]
pub type Input = (Vec<Event>, u32, u16);
#[cfg(pipeline)]
pub type Output = Vec<(u64, u64)>;

#[inline(never)]
#[no_mangle]
pub fn worker(x: &Input) -> Output {
    #[cfg(lookup)]
    {
        let idx = candidate::build(&x.0);
        x.1.iter().map(|q| candidate::query(&idx, q)).collect()
    }
    #[cfg(pipeline)]
    {
        candidate::aggregate(&x.0, x.1, x.2)
    }
}
#[cfg(all(lookup, probe))]
pub fn phases(x: &Input) -> (u128, u128) {
    use std::{hint::black_box, time::Instant};
    let t = Instant::now();
    let idx = black_box(candidate::build(&x.0));
    let build = t.elapsed().as_nanos();
    let t = Instant::now();
    let out: Output = x.1.iter().map(|q| candidate::query(&idx, q)).collect();
    black_box(&out);
    (build, t.elapsed().as_nanos() / x.1.len() as u128)
}
