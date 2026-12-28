// Inserted into tree_store::btree for a diagnostic build only.
#[derive(Default)]
struct Trace37 {
    pages: Vec<PageImpl>,
    ids: std::collections::HashMap<PageNumber, usize>,
    calls: Vec<(usize, [u8; 8])>,
}
thread_local! {
    static CAPTURE37: std::cell::RefCell<Option<Trace37>> = const { std::cell::RefCell::new(None) };
}
fn record37(page: &PageImpl, query: &[u8]) {
    CAPTURE37.with_borrow_mut(|buf| {
        if let Some(t) = buf {
            let i = *t.ids.entry(page.get_page_number()).or_insert_with(|| {
                t.pages.push(page.clone());
                t.pages.len() - 1
            });
            t.calls.push((i, query.try_into().unwrap()));
        }
    });
}
pub fn start37() {
    CAPTURE37.with_borrow_mut(|s| *s = Some(Trace37::default()));
}
pub fn replay37() {
    let trace = CAPTURE37.take().unwrap();
    let mut digest = 0u64;
    let mut leaves = 0;
    let start = std::time::Instant::now();
    for (i, query) in &trace.calls {
        let page = &trace.pages[*i];
        let result = if page.memory()[0] == BRANCH {
            let (slot, child) = BranchAccessor::new(page, Some(8)).child_for_key::<u64>(query);
            slot as u64 ^ u64::from_le_bytes(child.to_le_bytes())
        } else {
            leaves += 1;
            LeafAccessor::new(page.memory(), Some(8), None)
                .find_key::<u64>(query)
                .unwrap_or(usize::MAX) as u64
        };
        digest = digest.rotate_left(3) ^ result;
    }
    let elapsed = start.elapsed().as_nanos();
    eprintln!(
        "{},{},{},{},{}",
        trace.pages.len(),
        trace.calls.len(),
        leaves,
        digest,
        elapsed
    );
}
