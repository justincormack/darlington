#![no_std]
#[no_mangle]
pub unsafe extern "C" fn step(d: *mut u64,a: *const u64,b:*const u64,n:usize,m:usize)->u64 {
    let mut carry = false;
    for i in 0..n {
        let v = if i < m { *b.add(i) } else {0};
        let (s,c)=(*a.add(i)).carrying_add(v,carry);
        *d.add(i)=s;
        carry=c;
    }
    carry as u64
}
