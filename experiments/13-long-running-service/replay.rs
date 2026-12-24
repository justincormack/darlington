// Standalone open-loop client for the local Segcache experiment (Linux amd64).
use std::sync::{Arc, Barrier, OnceLock};
use std::{
    env,
    fs::File,
    io::{BufWriter, ErrorKind, Read, Write},
    net::TcpStream,
    thread,
    time::Duration,
};

const N: usize = 32;
const NS: u64 = 1_000_000_000;
const LARGE: usize = 2048;
const MUT: usize = LARGE + 128;
const MISS: usize = MUT + N * 256;
const STORED: &[u8] = b"STORED\r\n";
unsafe extern "C" {
    fn clock_gettime(clock: i32, t: *mut [i64; 2]) -> i32;
    fn sched_setaffinity(pid: i32, size: usize, set: *const u64) -> i32;
}
fn now() -> u64 {
    let mut ts = [0i64; 2];
    assert_eq!(unsafe { clock_gettime(1, &mut ts) }, 0);
    ts[0] as u64 * NS + ts[1] as u64
}
fn connect() -> TcpStream {
    let s = TcpStream::connect("127.0.0.1:31992").unwrap();
    s.set_nodelay(true).unwrap();
    s.set_read_timeout(Some(Duration::from_secs(3))).unwrap();
    s
}
struct Key {
    get: Vec<u8>,
    set: Vec<u8>,
    reply: Vec<u8>,
}
fn database(seed: u64) -> Vec<Key> {
    let mut s = connect();
    (0..=MISS)
        .map(|i| {
            let id = if i < MUT || i == MISS {
                i
            } else {
                MUT + (i - MUT) / 256
            };
            let k = format!("k{seed:08x}_{id:05}");
            let size = if (LARGE..MUT).contains(&i) {
                32768
            } else {
                256
            };
            let mut v = format!("v{i:05}_{seed:08x}").into_bytes();
            v.resize(size, i as u8);
            let get = format!("get {k}\r\n").into_bytes();
            let mut set = format!("set {k} 7 0 {size}\r\n").into_bytes();
            set.extend(&v);
            set.extend(b"\r\n");
            let mut reply = format!("VALUE {k} 7 {size}\r\n").into_bytes();
            reply.extend(v);
            reply.extend(b"\r\nEND\r\n");
            if i == MISS {
                reply = b"END\r\n".to_vec()
            } else if i < MUT || (i - MUT) % 256 == 0 {
                s.write_all(&set).unwrap();
                let mut b = [0; 8];
                s.read_exact(&mut b).unwrap();
                assert_eq!(b, STORED);
            }
            Key { get, set, reply }
        })
        .collect()
}
fn random(x: &mut u64) -> usize {
    *x ^= *x << 13;
    *x ^= *x >> 7;
    *x ^= *x << 17;
    *x as usize
}
fn shuffle<T>(v: &mut [T], seed: &mut u64) {
    for i in (1..v.len()).rev() {
        v.swap(i, random(seed) % (i + 1))
    }
}
#[derive(Clone, Copy)]
struct Request {
    key: usize,
    kind: u32,
}
fn schedule(seed: u64, c: usize, rate: usize, secs: usize, mode: &str) -> Vec<Request> {
    let mut rng = (seed << 16) + c as u64 + 1;
    let mut v = 0;
    let blocks = rate / (100 * N);
    let mut events = Vec::new();
    let mut reads = Vec::new();
    for sec in 0..=secs {
        let high = sec > 0
            && (mode == "large"
                || (mode != "ordinary" && (secs / 3 + 1..=2 * secs / 3).contains(&sec)));
        for _ in 0..blocks {
            let mut perm: Vec<_> = (0..100).collect();
            shuffle(&mut perm, &mut rng);
            for j in perm {
                let r = random(&mut rng);
                let item = MUT + c * 256;
                let (kind, key) = match j {
                    0..=4 => {
                        v = (v + 1) % 256;
                        (3, item + v)
                    }
                    5..=9 => (0, item + v),
                    10..=19 => (2, MISS),
                    _ => {
                        if sec > 0 {
                            reads.push(events.len())
                        }
                        if j == 20 || (high && j < 40) {
                            (1, LARGE + r % 128)
                        } else {
                            (0, r % LARGE)
                        }
                    }
                };
                events.push(Request { key, kind })
            }
        }
    }
    // Permute immutable hits alone. Preserve the full per-connection multiset.
    if mode == "even" {
        let mut items: Vec<_> = reads.iter().map(|&i| events[i]).collect();
        shuffle(&mut items, &mut rng);
        for (i, item) in reads.into_iter().zip(items) {
            events[i] = item
        }
    }
    events
}
struct Lane {
    socket: TcpStream,
    jobs: Vec<Request>,
    sent: usize,
    done: usize,
    offset: usize,
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let [rate, secs, seed, nthreads, idle] =
        std::array::from_fn(|i| args[i + 1].parse::<usize>().unwrap());
    let mode = &args[6];
    assert!(matches!(
        mode.as_str(),
        "ordinary" | "large" | "shift" | "even"
    ));
    assert!(rate % 3200 == 0 && N % nthreads == 0 && nthreads <= 4 && secs % 3 == 0);
    let db = database(seed as u64);
    let go = Arc::new(Barrier::new(nthreads + 1));
    let start = OnceLock::new();
    thread::scope(|scope| {
        for t in 0..nthreads {
            let (db, go, start) = (&db, &go, &start);
            scope.spawn(move||{
                let mask=1u64<<[1,2,3,5][t];
                assert_eq!(unsafe{sched_setaffinity(0,8,&mask)},0);
                let mut lanes:Vec<_>=(t..N).step_by(nthreads).map(|c|{
                    let socket=connect();socket.set_nonblocking(true).unwrap();
                    Lane{socket,jobs:schedule(seed as u64,c,rate,secs,mode),sent:0,done:0,offset:0}
                }).collect();
                let m=lanes.len();
                let len=rate*(secs+1)/nthreads;
                let mut rows=vec![[0u32;4];len];
                let mut buf=[0u8;65536];
                let mut sent=0;let mut done=0;
                go.wait();go.wait();
                let base=*start.get().unwrap();
                let due=|i:usize|base+((i*nthreads+t) as u64*NS)/rate as u64;
                while done<len{
                    while sent<len&&now()>=due(sent){
                        let l=&mut lanes[sent%m];
                        if l.sent-l.done<128{
                            let job=l.jobs[l.sent];
                            let k=&db[job.key];
                            let data=if job.kind==3{&k.set}else{&k.get};
                            let when=now();
                            match l.socket.write(data){
                                Ok(n)=>{
                                    assert_eq!(n,data.len());
                                    rows[sent][0]=job.kind;
                                    rows[sent][1]=(when-due(sent)).try_into().unwrap();
                                    l.sent+=1;sent+=1
                                },
                                Err(e) if e.kind()==ErrorKind::WouldBlock=>break,
                                other=>panic!("write {other:?}")
                            }
                        } else {break}
                    }
                    if done==sent {continue}
                    for (j,l) in lanes.iter_mut().enumerate(){
                        if l.done==l.sent{continue}
                        let first=due(l.done*m+j);
                        if now()>first+NS{
                            panic!("timeout lane {j} thread {t} scheduled {len} sent {sent} done {done}");
                        }
                        let n=match l.socket.read(&mut buf){
                            Ok(0)=>panic!("unexpected EOF"),
                            Ok(n)=>n,
                            Err(e) if e.kind()==ErrorKind::WouldBlock=>continue,
                            Err(e)=>panic!("{e}")
                        };
                        let received=now();
                        let mut input=&buf[..n];
                        while !input.is_empty(){
                            assert!(l.done<l.sent);
                            let job=l.jobs[l.done];
                            let expected=if job.kind==3{STORED}else{&db[job.key].reply};
                            let take=input.len().min(expected.len()-l.offset);
                            assert!(input[..take]==expected[l.offset..l.offset+take],"response mismatch at {}",l.done);
                            l.offset+=take;input=&input[take..];
                            if l.offset==expected.len(){
                                let i=l.done*m+j;
                                rows[i][2]=(received-due(i)).try_into().unwrap();
                                rows[i][3]=(sent-done) as u32;
                                done+=1;l.done+=1;l.offset=0
                            }
                        }
                    }
                }
                thread::sleep(Duration::from_millis(idle as u64));
                for l in &mut lanes{
                    let key=l.jobs.iter().rev().find(|r|r.kind==3).unwrap().key;
                    let k=&db[key];
                    l.socket.set_nonblocking(false).unwrap();
                    l.socket.write_all(&k.get).unwrap();
                    let mut out=vec![0;k.reply.len()];
                    l.socket.read_exact(&mut out).unwrap();
                    assert_eq!(out,k.reply)
                }
                drop(lanes);
                let mut f=BufWriter::new(File::create(format!("rows{t}")).unwrap());
                for row in rows{for x in row{f.write_all(&x.to_le_bytes()).unwrap()}}
            });
        }
        go.wait();
        let epoch = now() + 100_000_000;
        start.set(epoch).unwrap();
        println!("{epoch}");
        std::io::stdout().flush().unwrap();
        go.wait();
    });
}
