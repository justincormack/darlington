// Included only in the separate single-threaded allocation probe.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::Relaxed};

struct Counts;
#[global_allocator]
static SYSTEM: Counts = Counts;
static ON: AtomicBool = AtomicBool::new(false);
static REQUESTS: AtomicUsize = AtomicUsize::new(0);
static BYTES: AtomicUsize = AtomicUsize::new(0);
static LIVE: AtomicUsize = AtomicUsize::new(0);
static PEAK: AtomicUsize = AtomicUsize::new(0);

fn record(size: usize) {
    REQUESTS.fetch_add(1, Relaxed);
    BYTES.fetch_add(size, Relaxed);
    PEAK.fetch_max(LIVE.fetch_add(size, Relaxed) + size, Relaxed);
}

// Delegate each operation unchanged, including realloc failure semantics.
// No logging or allocation from within allocator callbacks.
unsafe impl GlobalAlloc for Counts {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        let p = unsafe { System.alloc(layout) };
        if !p.is_null() && ON.load(Relaxed) {
            record(layout.size());
        }
        p
    }

    unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
        let p = unsafe { System.alloc_zeroed(layout) };
        if !p.is_null() && ON.load(Relaxed) {
            record(layout.size());
        }
        p
    }

    unsafe fn dealloc(&self, p: *mut u8, layout: Layout) {
        if ON.load(Relaxed) {
            LIVE.fetch_sub(layout.size(), Relaxed);
        }
        unsafe { System.dealloc(p, layout) };
    }

    unsafe fn realloc(&self, p: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        let q = unsafe { System.realloc(p, layout, new_size) };
        if !q.is_null() && ON.load(Relaxed) {
            LIVE.fetch_sub(layout.size(), Relaxed);
            record(new_size);
        }
        q
    }
}

fn probe<G: Grid>(c: Config, wire: &[Vec<u8>]) -> Result<(), String> {
    ON.store(true, Relaxed);
    let s = service::<G, false>(black_box(c), black_box(wire));
    ON.store(false, Relaxed);
    let s = s?;
    assert_eq!(LIVE.load(Relaxed), 0);
    println!("{} {} {} {}", REQUESTS.load(Relaxed), BYTES.load(Relaxed),
             PEAK.load(Relaxed), s.digest);
    Ok(())
}
