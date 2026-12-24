// Supplemental checks prompted by packed marks. Compile with the same cfg as hidden.rs.
#![forbid(unsafe_code)]
mod update;
fn main() {
    for n in [7,8,9,31,32,33,63,64,65,127,128,129,255,256,257,65535,65536,65537] {
        let mut ids:Vec<_>=(0..n).rev().collect();
        if !cfg!(distinct) {
            ids.extend((0..n).step_by(3));
            ids.extend([n-1,0,n-1,n-1]);
        }
        let start:Vec<u64>=(0..n).map(|i| if i%5==0 {u64::MAX-2} else {i as u64}).collect();
        let mut got=start.clone();
        let mut want=start.clone();
        let amounts:Vec<_>=(0..=ids.len()).map(|k| (k%11) as u64).collect();
        for (k,&i) in ids.iter().enumerate() {
            want[i]=start[i].saturating_add(if cfg!(corrected) {amounts[k]} else {4});
        }
        #[cfg(corrected)]
        let apply=|c:&mut [u64],xs:&[usize]| update::apply(c,xs,&amounts[..xs.len()]);
        #[cfg(not(corrected))]
        let apply=|c:&mut [u64],xs:&[usize]| update::apply(c,xs,4);
        assert!(apply(&mut got,&ids) && got==want, "wrong result n={n}");
        ids.push(n);
        assert!(!apply(&mut got,&ids) && got==want,"bad suffix n={n}");
    }
}
