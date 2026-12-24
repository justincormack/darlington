#![forbid(unsafe_code)]
mod update;
use std::{time::Instant,hint::black_box};

fn check(start: &[u64], ids: &[usize], amounts: &[u64]) {
    let mut got=start.to_vec();
    let mut expected=start.to_vec();
    let valid=ids.iter().all(|&i| i<start.len()) &&
        (!cfg!(corrected) || amounts.len()==ids.len());
    if valid {
        // Compute each output separately, looking up the last observation.
        for (i,x) in expected.iter_mut().enumerate() {
            if let Some(k)=ids.iter().rposition(|&j| j==i) {
                *x=x.saturating_add(if cfg!(corrected) { amounts[k] } else { amounts[0] });
            }
        }
    }
    #[cfg(corrected)]
    let accepted=update::apply(&mut got,ids,amounts);
    #[cfg(not(corrected))]
    let accepted=update::apply(&mut got,ids,amounts[0]);
    assert_eq!((accepted,got),(valid,expected),"start={start:?}, ids={ids:?}, amounts={amounts:?}");
}

fn tests() {
    let mut count=0;
    for n in 0..=4usize {
        for len in 0..=5u32 {
            for mut code in 0..(n+1).pow(len) {
                let mut ids=vec![];
                for _ in 0..len { ids.push(code%(n+1)); code/=n+1; }
                if cfg!(distinct) && (0..ids.len()).any(|j| ids[..j].contains(&ids[j])) { continue; }
                for base in [0,1,11,u64::MAX] {
                    let start:Vec<_>=(0..n).map(|i| [0,7,u64::MAX-2,u64::MAX][i]).collect();
                    let amounts=if cfg!(corrected) {
                        (0..len).map(|k| base.wrapping_add(k as u64*5)).collect::<Vec<_>>()
                    }else{vec![base]};
                    check(&start,&ids,&amounts);
                    count+=1;
                }
            }
        }
    }
    check(&[3,0], &[1, usize::MAX], &[1,3]);
    #[cfg(corrected)] {
        check(&[3,0], &[0,1], &[3]);
        check(&[3,0], &[], &[6]);
        check(&[u64::MAX-5,1], &[0,1,0], &[11,4,0]);
        count+=3;
    }
    println!("{}",count+1);
}
fn main() {
    let args:Vec<_>=std::env::args().skip(1).map(|s|s.parse::<usize>().unwrap()).collect();
    if args.is_empty(){return tests()}
    let [n,m,seed,reps]=args[..] else {panic!()};
    let mut x=seed as u64;
    let mut rand=||{x^=x<<13; x^=x>>7; x^=x<<17; x as usize};
    let mut pool=Vec::new();
    for j in 0..16 {
        let ids=if cfg!(distinct) {
            let mut a:Vec<_>=(0..n).collect();
            for i in 0..m { a.swap(i,i+rand()%(n-i)); }
            a.truncate(m);
            a
        }else{ (0..m).map(|_|rand()%n).collect() };
        let steps:Vec<_>=(0..m).map(|i| (1+(i+j)%17) as u64).collect();
        pool.push((ids,steps));
    }
    let mut cells=vec![7;n];
    let start=Instant::now();
    for j in 0..reps {
        let (ids,amt)=&pool[j%16];
        #[cfg(corrected)]
        let step=black_box(amt.as_slice());
        #[cfg(not(corrected))]
        let step=black_box(amt[0]);
        assert!(update::apply(black_box(&mut cells),black_box(ids),step));
    }
    let ns=start.elapsed().as_nanos();
    let hash=cells.iter().fold(0u64,|acc,&v|acc.wrapping_mul(7919).wrapping_add(v));
    println!("{ns} {hash}");
}
