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

// Reduction after the product preserves the final sum modulo 2^128.
// The compiler can retain the complete residue between Horner stages.
#[inline(always)]
fn madd(u: u128, v: u128, w: u128) -> u128 {
    u.wrapping_mul(v).wrapping_add(w)
}

/// The caller provides 48 contiguous initialized immutable bytes aligned to 8.
#[no_mangle]
pub extern "C" fn vmadd(p: &[V; 3]) -> V {
    let [u, v, w] = *p;
    V::split(madd(u.value(), v.value(), w.value()))
}

#[no_mangle]
pub extern "C" fn poly(p: &[V; 4]) -> V {
    let [x, a, b, c] = *p;
    let x = x.value();
    // t = a*x+b modulo 2^128. The second multiply-add gives a*x^2+b*x+c.
    let t = madd(a.value(), x, b.value());
    V::split(madd(t, x, c.value()))
}

/// Add the initial operands modulo 2^128 and write only the live prefix.
///
/// # Safety
/// p must point to two contiguous initialized V values, and out to two
/// writable u64 slots. Both must be aligned to 8. The slots must start
/// at p or be disjoint from both inputs. The caller must allow reads of
/// both operands and exclusive writes to the slots during this call.
/// Raw pointers permit the in-place case without overlapping references.
#[no_mangle]
pub unsafe extern "C" fn add_into(p: *const V, out: *mut u64, cap: u64) -> u64 {
    if cap > 2 {
        return 255;
    }
    // Snapshot both inputs before any store can overwrite the first.
    let [a, b] = unsafe { p.cast::<[V; 2]>().read() };
    let sum = V::split(a.value().wrapping_add(b.value()));
    let len = if sum.hi != 0 { 2 } else { (sum.lo != 0) as u64 };
    if len > cap {
        return 254;
    }
    // Both error paths and the empty prefix leave every slot untouched.
    if len != 0 {
        unsafe { out.write(sum.lo) };
        if len == 2 {
            unsafe { out.add(1).write(sum.hi) };
        }
    }
    len
}
