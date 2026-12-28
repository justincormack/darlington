// Embedded, closed-loop redb client. Check mode adds a full independent ordered-map oracle.
use redb::{Database, ReadableDatabase, ReadableTable, ReadableTableMetadata, TableDefinition};
use std::{
    collections::BTreeMap,
    env, fs,
    hint::black_box,
    time::{Duration, Instant},
};
type Model = BTreeMap<u64, Vec<u8>>;
const T: TableDefinition<u64, &[u8]> = TableDefinition::new("records");
const N: u64 = 16384;
fn next(x: &mut u64) -> u64 {
    *x ^= *x << 13;
    *x ^= *x >> 7;
    *x ^= *x << 17;
    *x
}
fn value(k: u64, v: u64) -> Vec<u8> {
    let mut b = vec![(k ^ v) as u8; if k % 13 == 0 { 1024 } else { 64 }];
    b[..8].copy_from_slice(&k.to_le_bytes());
    b[8..16].copy_from_slice(&v.to_le_bytes());
    b
}
fn initial(seed: u64) -> Model {
    (0..N).map(|k| (k, value(k, seed))).collect()
}
fn open(path: &str) -> Database {
    Database::builder()
        .set_cache_size(8 << 20)
        .open(path)
        .unwrap()
}
fn populate(path: &str, seed: u64, history: u64) {
    assert!(!std::path::Path::new(path).exists());
    let db = Database::create(path).unwrap();
    let mut keys: Vec<_> = (0..N).collect();
    let mut r = history;
    for i in (1..keys.len()).rev() {
        keys.swap(i, next(&mut r) as usize % (i + 1));
    }
    for chunk in keys.chunks(4096) {
        let w = db.begin_write().unwrap();
        {
            let mut t = w.open_table(T).unwrap();
            for &k in chunk {
                t.insert(k, value(k, seed).as_slice()).unwrap();
            }
        }
        w.commit().unwrap();
    }
}
fn verify(db: &Database, m: &Model) {
    let r = db.begin_read().unwrap();
    let t = r.open_table(T).unwrap();
    assert_eq!(t.len().unwrap() as usize, m.len());
    let mut it = t.iter().unwrap();
    for (k, v) in m {
        let (a, b) = it.next().unwrap().unwrap();
        assert_eq!(a.value(), *k);
        assert_eq!(b.value(), v);
    }
    assert!(it.next().is_none());
}
fn mark(start: Instant, path: &str, phase: &str, ops: u64, bytes: u64, digest: u64) {
    let wall = start.elapsed().as_nanos();
    let mut ts = libc::timespec {
        tv_sec: 0,
        tv_nsec: 0,
    };
    // SAFETY: writable timespec, valid Linux process clock.
    assert_eq!(
        unsafe { libc::clock_gettime(libc::CLOCK_PROCESS_CPUTIME_ID, &mut ts) },
        0
    );
    let cpu = ts.tv_sec * 1_000_000_000 + ts.tv_nsec;
    let field = |file, key: &str| {
        fs::read_to_string(file)
            .unwrap()
            .lines()
            .find(|x| x.starts_with(key))
            .unwrap()
            .split_whitespace()
            .nth(1)
            .unwrap()
            .parse::<u64>()
            .unwrap()
    };
    let rss = field("/proc/self/status", "VmRSS:");
    let peak = field("/proc/self/status", "VmHWM:");
    let writes = field("/proc/self/io", "write_bytes:");
    let reads = field("/proc/self/io", "read_bytes:");
    let size = fs::metadata(path).unwrap().len();
    println!("{phase},{wall},{cpu},{ops},{bytes},{digest},{rss},{peak},{writes},{reads},{size}");
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let (mode, path, seed) = (&args[1][..], &args[2][..], args[3].parse::<u64>().unwrap());
    if mode == "init" {
        return populate(path, seed, args[4].parse().unwrap());
    }
    if mode == "crash" {
        let db = open(path);
        let w = db.begin_write().unwrap();
        w.open_table(T)
            .unwrap()
            .insert(u64::MAX, b"committed".as_slice())
            .unwrap();
        w.commit().unwrap();
        let w = db.begin_write().unwrap();
        w.open_table(T).unwrap().remove(0).unwrap();
        std::process::exit(73);
    }
    let start = Instant::now();
    if mode == "recover" {
        let db = open(path);
        mark(start, path, "recovered", 0, 0, 0);
        let mut m = initial(seed);
        m.insert(u64::MAX, b"committed".to_vec());
        verify(&db, &m);
        return;
    }
    if mode == "boundary" {
        let db = open(path);
        let m = initial(seed);
        verify(&db, &m);
        let r = db.begin_read().unwrap();
        assert!(matches!(
            r.open_table(TableDefinition::<u64, u64>::new("records")),
            Err(redb::TableError::TableTypeMismatch { .. })
        ));
        assert!(matches!(
            r.open_table(TableDefinition::<u64, u64>::new("absent")),
            Err(redb::TableError::TableDoesNotExist(_))
        ));
        for abort in [true, false] {
            let w = db.begin_write().unwrap();
            {
                let mut t = w.open_table(T).unwrap();
                for k in [0, u64::MAX, u64::MAX, 1] {
                    t.insert(k, &[][..]).unwrap();
                }
                t.remove(1).unwrap();
            }
            if abort {
                w.abort().unwrap();
                verify(&db, &m);
            } else {
                w.commit().unwrap();
            }
        }
        let t = r.open_table(T).unwrap();
        assert_eq!(t.get(0).unwrap().unwrap().value(), m[&0]);
        assert!(t.get(u64::MAX).unwrap().is_none());
        let mut updated = m;
        updated.insert(0, vec![]);
        updated.insert(u64::MAX, vec![]);
        updated.remove(&1);
        verify(&db, &updated);
        return;
    }
    let check = mode == "check";
    assert!(check || mode == "run");
    let class = &args[4][..];
    let mut model = if check { initial(seed) } else { Model::new() };
    let mut rng = seed;
    let mut ops = 0;
    let mut bytes = 0;
    let mut hash = 0u64;
    macro_rules! log {
        ($p:expr) => {
            mark(start, path, $p, ops, bytes, hash)
        };
    }
    log!("start");
    let db = open(path);
    log!("open");
    if check {
        verify(&db, &model);
    }
    match class {
        "point" | "range" => {
            for _ in 0..32 {
                let r = db.begin_read().unwrap();
                let t = r.open_table(T).unwrap();
                if class == "point" {
                    for _ in 0..6000 {
                        let k = next(&mut rng) % (N + 2048);
                        let hit = t.get(k).unwrap();
                        let b = hit.as_ref().map(|v| v.value());
                        if check {
                            assert_eq!(b, model.get(&k).map(Vec::as_slice));
                        }
                        hash = hash.rotate_left(7)
                            ^ b.map_or(u64::MAX, |v| {
                                u64::from_le_bytes(v[..8].try_into().unwrap())
                            });
                        ops += 1;
                    }
                } else {
                    for _ in 0..128 {
                        let k = next(&mut rng) % N;
                        let end = k + 64;
                        let mut expected = model.range(k..end);
                        for row in t.range(k..end).unwrap() {
                            let (a, b) = row.unwrap();
                            let v = b.value();
                            if check {
                                let (&key, val) = expected.next().unwrap();
                                assert_eq!((a.value(), v), (key, val.as_slice()));
                            }
                            hash = hash.rotate_left(7) ^ a.value() ^ u64::from(v[8]);
                        }
                        if check {
                            assert!(expected.next().is_none());
                        }
                        ops += 1;
                    }
                }
            }
        }
        "churn" | "control" => {
            let burst = class == "churn";
            for cycle in 0..if burst { 8 } else { 1 } {
                for (phase, count) in [
                    ("grow", if burst { 1024 } else { 32 }),
                    ("mix", if burst { 3072 } else { 32 }),
                ] {
                    let w = db.begin_write().unwrap();
                    {
                        let mut t = w.open_table(T).unwrap();
                        for j in 0..count {
                            let x = next(&mut rng);
                            let k = if phase == "grow" {
                                N + cycle * 1024 + j
                            } else {
                                x % (N + 1024 * (cycle + 1))
                            };
                            let del = phase == "mix" && (x >> 32) % 4 == 0;
                            let v = value(k, x);
                            bytes += 8 + if del { 0 } else { v.len() as u64 };
                            let old = if del {
                                t.remove(k).unwrap()
                            } else {
                                t.insert(k, v.as_slice()).unwrap()
                            };
                            if check {
                                let e = if del {
                                    model.remove(&k)
                                } else {
                                    model.insert(k, v)
                                };
                                assert_eq!(old.as_ref().map(|b| b.value()), e.as_deref());
                            }
                            hash = hash.rotate_left(7) ^ old.map_or(0, |b| b.value()[8] as u64 + 1);
                            ops += 1;
                        }
                    }
                    w.commit().unwrap();
                    log!(phase);
                }
                if burst {
                    std::thread::sleep(Duration::from_millis(10));
                    log!("idle");
                }
            }
        }
        _ => panic!(),
    }
    black_box(hash);
    log!("foreground");
    drop(db);
    log!("closed");
    let db = open(path);
    {
        let r = db.begin_read().unwrap();
        let t = r.open_table(T).unwrap();
        hash ^= t.len().unwrap();
        black_box(t.get(seed % N).unwrap());
    }
    log!("reopened");
    if check {
        verify(&db, &model);
    }
    drop(db);
    log!("done");
}
