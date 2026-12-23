use super::idiomatic::{once, produce, scan};
use super::{Grid, Report, initial};
use std::rc::Rc;

// Reproduce the boxed producer only for the matched conversion control.
#[inline(never)]
#[allow(clippy::vec_box)]
fn checkpoint(n: usize) -> Vec<Box<u64>> {
    (0..n).map(|i| Box::new(initial(i))).collect()
}

#[derive(Clone)]
pub struct Shared<const NATIVE: bool, const SEEN: bool>(Rc<Vec<u64>>);

pub type Matched = Shared<false, false>;
pub type Native = Shared<true, false>;
pub type Seen = Shared<true, true>;

impl<const NATIVE: bool, const SEEN: bool> Grid for Shared<NATIVE, SEEN> {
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

    fn prepare(n: usize, convert: bool) -> Self {
        let values = if convert && !NATIVE {
            let boxes = checkpoint(n);
            boxes.iter().map(|v| **v).collect()
        } else {
            produce(n, convert)
        };
        Self(Rc::new(values))
    }
    fn cells(&self) -> &[u64] {
        &self.0
    }

    fn apply(&mut self, width: usize, msg: &Report) -> bool {
        match msg {
            Report::Scan(0) => (),
            Report::Scan(s) => scan(Rc::make_mut(&mut self.0).as_mut_slice(), width, *s),
            Report::External(ids) => {
                if !ids.iter().all(|&i| i < self.0.len()) {
                    return false;
                }
                if ids.is_empty() {
                    return true;
                }
                if SEEN {
                    once(
                        Rc::make_mut(&mut self.0).as_mut_slice(),
                        ids.iter().copied(),
                    );
                } else {
                    let original = Rc::clone(&self.0);
                    let out = Rc::make_mut(&mut self.0);
                    for &i in ids {
                        out[i] = original[i].saturating_add(1);
                    }
                }
            }
        }
        true
    }
}
