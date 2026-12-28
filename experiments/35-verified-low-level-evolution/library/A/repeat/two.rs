#![no_std]

#[derive(Clone, Copy)]
#[repr(C)]
pub struct V {
    pub lo: u64,
    pub hi: u64,
}

impl V {
    #[inline(always)]
    fn value(self) -> u128 {
        (self.hi as u128) << 64 | self.lo as u128
    }

    #[inline(always)]
    fn split(value: u128) -> Self {
        Self {
            lo: value as u64,
            hi: (value >> 64) as u64,
        }
    }
}

#[no_mangle]
pub extern "C" fn vlen(p: &[V; 1]) -> u64 {
    if p[0].hi != 0 {
        2
    } else {
        (p[0].lo != 0) as u64
    }
}

#[no_mangle]
pub extern "C" fn vcmp(p: &[V; 2]) -> u64 {
    let a = p[0].value();
    let b = p[1].value();
    if a < b {
        0
    } else {
        1 + (a > b) as u64
    }
}

#[no_mangle]
pub extern "C" fn vadd(p: &[V; 2]) -> V {
    V::split(p[0].value().wrapping_add(p[1].value()))
}

#[no_mangle]
pub extern "C" fn vsub(p: &[V; 2]) -> V {
    V::split(p[0].value().wrapping_sub(p[1].value()))
}

#[no_mangle]
pub extern "C" fn vmul(p: &[V; 2]) -> V {
    V::split(p[0].value().wrapping_mul(p[1].value()))
}

#[no_mangle]
pub extern "C" fn poly(p: &[V; 4]) -> V {
    // Exactly 0 or 1 when the high limb and all but the low bit vanish.
    if (p[0].hi | (p[0].lo >> 1)) == 0 {
        // At one both multiplies are identities. At zero only c survives.
        let sum = p[1].value().wrapping_add(p[2].value()).wrapping_add(p[3].value());
        return if p[0].lo == 1 { V::split(sum) } else { p[3] };
    }
    // General Horner evaluation, retaining both words at each step.
    let x = p[0].value();
    let t = p[1].value().wrapping_mul(x).wrapping_add(p[2].value());
    V::split(t.wrapping_mul(x).wrapping_add(p[3].value()))
}
