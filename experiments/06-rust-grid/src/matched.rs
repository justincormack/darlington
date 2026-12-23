use super::{Grid, Report, initial};
use std::rc::Rc;

// Reproduce the boxed producer only for the matched conversion control.
#[inline(never)]
#[allow(clippy::vec_box)]
fn checkpoint(n: usize) -> Vec<Box<u64>> {
    (0..n).map(|i| Box::new(initial(i))).collect()
}

#[derive(Clone)]
pub struct Matched(Rc<Vec<u64>>);

impl Grid for Matched {
    fn prepare(n: usize, convert: bool) -> Self {
        let values = if convert {
            let boxes = checkpoint(n);
            boxes.iter().map(|v| **v).collect()
        } else {
            (0..n).map(initial).collect()
        };
        Self(Rc::new(values))
    }
    fn cells(&self) -> &[u64] {
        &self.0
    }

    fn apply(&mut self, width: usize, msg: &Report) -> bool {
        match msg {
            Report::Scan(0) => (),
            Report::Scan(s) => {
                for row in Rc::make_mut(&mut self.0).chunks_exact_mut(width) {
                    for x in row.iter_mut().step_by(*s as usize) {
                        *x = x.saturating_add(1);
                    }
                }
            }
            Report::External(ids) => {
                if !ids.iter().all(|&i| i < self.0.len()) {
                    return false;
                }
                if !ids.is_empty() {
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
