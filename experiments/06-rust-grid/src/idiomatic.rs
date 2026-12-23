use super::{Grid, Report, initial};

#[derive(Clone)]
pub struct Owned(Vec<u64>);

pub(super) fn produce(n: usize, checkpoint: bool) -> Vec<u64> {
    let cells: Vec<_> = (0..n).map(initial).collect();
    // At the checkpoint boundary the caller transfers an existing vector.
    if checkpoint {
        std::hint::black_box(cells)
    } else {
        cells
    }
}

pub(super) fn scan(cells: &mut [u64], width: usize, step: u8) {
    for row in cells.chunks_exact_mut(width) {
        for x in row.iter_mut().step_by(usize::from(step)) {
            *x = x.saturating_add(1);
        }
    }
}

// Call only after checking the entire interval for invalid positions.
pub(super) fn once(cells: &mut [u64], ids: impl Iterator<Item = usize>) {
    let mut seen = vec![false; cells.len()];
    for i in ids {
        if !seen[i] {
            cells[i] = cells[i].saturating_add(1);
            seen[i] = true;
        }
    }
}

impl Grid for Owned {
    type Message<'a> = Report;

    fn decode(wire: &[Vec<u8>]) -> Result<[Report; 6], &'static str> {
        super::decode(wire)
    }

    #[cfg(feature = "recycle")]
    fn receive<'a>(
        rx: &'a mut super::receiver::Receiver,
        feed: &mut super::receiver::Feed<'_>,
    ) -> Result<[Self::Message<'a>; 6], &'static str> {
        rx.materialise(feed)
    }

    fn prepare(n: usize, checkpoint: bool) -> Self {
        Self(produce(n, checkpoint))
    }

    fn cells(&self) -> &[u64] {
        &self.0
    }

    fn apply(&mut self, width: usize, msg: &Report) -> bool {
        match msg {
            Report::Scan(0) => (),
            Report::Scan(s) => scan(&mut self.0, width, *s),
            Report::External(ids) => {
                if !ids.iter().all(|&i| i < self.0.len()) {
                    return false;
                }
                if !ids.is_empty() {
                    once(&mut self.0, ids.iter().copied());
                }
            }
        }
        true
    }
}
