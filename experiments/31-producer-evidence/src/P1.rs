use core::arch::asm;

#[no_mangle]
pub unsafe extern "C" fn worker(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut sum = 0u64;
    asm!(
        "mov {last}, [{ptr}]",
        ".p2align 4",
        "2:",
        "mov {next}, [{ptr} + 8]",
        "add {ptr}, 8",
        "xor {last}, {next}",
        "popcnt {last}, {last}",
        "add {sum}, {last}",
        "mov {last}, {next}",
        "dec {remaining}",
        "jnz 2b",
        ptr = inout(reg) x => _,
        remaining = inout(reg) n - 1 => _,
        sum = inout(reg) sum,
        last = out(reg) _,
        next = out(reg) _,
        options(nostack, readonly),
    );
    sum
}
