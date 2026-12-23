// Only the external measurement driver calls these wrappers.
// It owns a live allocation with n initialized words and no concurrent writer.
// The typed entry also requires u64 alignment. All lengths fit in isize bytes.
#[path = "src/reduction.rs"]
mod reduction;
use std::slice;

#[unsafe(no_mangle)]
unsafe extern "C" fn rust_words(p: *const u8, n: usize) -> u64 {
    reduction::sum_words(unsafe { slice::from_raw_parts(p.cast(), n) })
}
#[unsafe(no_mangle)]
unsafe extern "C" fn rust_bytes(p: *const u8, n: usize) -> u64 {
    reduction::sum_bytes(unsafe { slice::from_raw_parts(p, n * 8) }).unwrap_or(0)
}
