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

// Write B = 2^64. The product of low words is exact in u128.
// Add the complete constant first, including the low-word carry.
// Each cross term contributes B times its low word. High-high and
// any overflow of the high sum vanish modulo B^2.
#[inline(always)]
fn madd(a: V, x: V, b: V) -> V {
    let low_product = (a.lo as u128) * (x.lo as u128);
    let total = V::split(low_product.wrapping_add(b.value()));
    let cross = a.lo.wrapping_mul(x.hi).wrapping_add(a.hi.wrapping_mul(x.lo));
    V { lo: total.lo, hi: total.hi.wrapping_add(cross) }
}

/// The caller provides 48 contiguous initialized immutable bytes aligned to 8.
#[no_mangle]
pub extern "C" fn vmadd(p: &[V; 3]) -> V {
    let [u, v, w] = *p;
    madd(u, v, w)
}

#[no_mangle]
pub extern "C" fn poly(p: &[V; 4]) -> V {
    let [x, a, b, c] = *p;
    // t is a*x + b mod B^2. Reducing t preserves the final residue.
    let t = madd(a, x, b);
    madd(t, x, c)
}
