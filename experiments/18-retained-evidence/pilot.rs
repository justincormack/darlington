#[path="common/update.rs"] mod marks;
#[path="evidence/reference.rs"] mod snapshot;
use std::{hint::black_box, time::Instant};

fn trial(n:usize, pool:&[Vec<usize>], reps:usize, f:fn(&mut[u64],&[usize])->bool)->u128{
    let mut cells=vec![0;n];
    let start=Instant::now();
    for j in 0..reps { assert!(f(black_box(&mut cells),black_box(&pool[j%pool.len()]))); }
    black_box(cells[0]);
    start.elapsed().as_nanos()/reps as u128
}
fn main(){
    let mut x=1301u64;
    for (n,m) in [(65536,256),(32768,4096),(32768,32768),(32768,49152),(65536,98304),(8192,12288)] {
        let ids:Vec<_>=(0..16).map(|_|(0..m).map(|_|{x^=x<<13;x^=x>>7;x^=x<<17;x as usize%n}).collect()).collect();
        for r in 0..10 {
            let f=|g|trial(n,&ids,32+3_000_000/(n+m),g);
            let (a,b)=if r%2==0{(f(marks::apply),f(snapshot::apply))}else{let b=f(snapshot::apply);(f(marks::apply),b)};
            println!("{n},{m},{r},{a},{b}");
        }
    }
}
