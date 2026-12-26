use core::arch::asm;

#[no_mangle]
pub unsafe extern "C" fn worker(x: *const u64, n: usize, y: *mut u32) {
    asm!(
        "xor {sum:e}, {sum:e}",
        "mov dword ptr [{y}], {sum:e}",
        "test {n}, {n}",
        "jz 3f",
        "xor {i:e}, {i:e}",
        "2:",
        "xor {count:e}, {count:e}",
        "popcnt {count}, qword ptr [{x} + {i}*8]",
        "add {sum:e}, {count:e}",
        "inc {i}",
        "mov dword ptr [{y} + {i}*4], {sum:e}",
        "cmp {i}, {n}",
        "jb 2b",
        "3:",
        x = in(reg) x,
        n = in(reg) n,
        y = in(reg) y,
        i = out(reg) _,
        sum = out(reg) _,
        count = out(reg) _,
        options(nostack),
    );
}
