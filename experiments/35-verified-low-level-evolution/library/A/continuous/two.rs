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
    let x = p[0];
    // No bit apart from bit 0 may be set. Thus x*x = x and
    // a*x*x + b*x + c = (a+b)*x + c modulo 2^128.
    if (x.hi | (x.lo >> 1)) == 0 {
        let mask = x.lo.wrapping_neg(); // 0 or u64::MAX
        let sum = V::split(p[1].value().wrapping_add(p[2].value()));
        let scaled = V { lo: sum.lo & mask, hi: sum.hi & mask };
        return V::split(scaled.value().wrapping_add(p[3].value()));
    }
    core::hint::cold_path();
    // General Horner steps retain both words through the adapter.
    let [x, a, b, c] = *p;
    let x = x.value();
    let t = a.value().wrapping_mul(x).wrapping_add(b.value());
    V::split(t.wrapping_mul(x).wrapping_add(c.value()))
}
