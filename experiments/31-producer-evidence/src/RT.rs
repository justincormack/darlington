#[no_mangle]
pub unsafe extern "C" fn worker(x: *const u64, n: usize, y: *mut u32) {
    let mut sum = 0u32;
    y.write(sum);
    let mut i = 0usize;
    while i < n {
        sum += x.add(i).read().count_ones();
        i += 1;
        y.add(i).write(sum);
    }
}
