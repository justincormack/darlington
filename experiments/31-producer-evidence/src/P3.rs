use core::arch::asm;

#[no_mangle]
pub unsafe extern "C" fn worker(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let m = n - 1;
    let mut sum = 0u64;
    asm!(
        "test {groups}, {groups}",
        "jz 3f",
        "2:",
        "mov {a}, [{p} + 8]",
        "mov {b}, [{p} + 16]",
        "mov {c}, [{p} + 24]",
        "mov {d}, [{p} + 32]",
        "xor {prev}, {a}",
        "xor {a}, {b}",
        "xor {b}, {c}",
        "xor {c}, {d}",
        "popcnt {prev}, {prev}",
        "popcnt {a}, {a}",
        "popcnt {b}, {b}",
        "popcnt {c}, {c}",
        "add {prev}, {a}",
        "add {b}, {c}",
        "add {prev}, {b}",
        "add {sum}, {prev}",
        "mov {prev}, {d}",
        "add {p}, 32",
        "dec {groups}",
        "jnz 2b",
        "3:",
        "test {tail}, {tail}",
        "jz 5f",
        "4:",
        "mov {a}, [{p} + 8]",
        "xor {prev}, {a}",
        "popcnt {prev}, {prev}",
        "add {sum}, {prev}",
        "mov {prev}, {a}",
        "add {p}, 8",
        "dec {tail}",
        "jnz 4b",
        "5:",
        p = inout(reg) x => _,
        prev = inout(reg) *x => _,
        groups = inout(reg) (m / 4) => _,
        tail = inout(reg) (m % 4) => _,
        sum = inout(reg) sum,
        a = out(reg) _,
        b = out(reg) _,
        c = out(reg) _,
        d = out(reg) _,
        options(nostack, readonly),
    );
    sum
}
