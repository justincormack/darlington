from common import *
for k,t in [('p1','chunks'),('p2','parity')]:
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        calibration(d,t)
        shutil.copy(D/'pilot'/k/'service.rs',d)
        (d/'main.rs').write_text('''mod producer; mod reference; mod service;
fn main() {
    for n in 0..5 {
        for code in 0..5usize.pow(6) {
            let ids: Vec<_>=(0..6).map(|j|code/5usize.pow(j)%5).collect();
            let mut x=vec![2u64;n];
            let mut y=x.clone();
            reference::run(&mut x,&ids);
            service::run(&mut y,&ids);
            assert_eq!(x,y);
        }
    }
}''')
        sp.run(['rustc','+1.99.1','--edition=2024','-O','main.rs'],cwd=d,check=True)
        sp.run([d/'main'],check=True)
        print(t,'78125 passed')
