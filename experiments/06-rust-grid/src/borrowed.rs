//! Experiment 07. Keep the two fragments in the caller's immutable buffers.
use super::Grid;
use super::idiomatic::{once, produce, scan};

pub struct Borrowed(Vec<u64>);

// Delegate clone_from so a finished snapshot can keep its allocation.
impl Clone for Borrowed {
    fn clone(&self) -> Self {
        Self(self.0.clone())
    }

    fn clone_from(&mut self, source: &Self) {
        self.0.clone_from(&source.0);
    }
}

type Words<'a> = &'a [[u8; 4]];

pub enum Message<'a> {
    Scan(u8),
    External([Words<'a>; 2]),
}

/// Observe the very same ID sequence used for validation and writes.
pub fn positions<'a>([first, second]: [Words<'a>; 2]) -> impl Iterator<Item = usize> + Clone + 'a {
    first
        .iter()
        .chain(second.iter())
        .map(|&x| u32::from_le_bytes(x) as usize)
}

impl Grid for Borrowed {
    type Message<'a> = Message<'a>;

    fn decode(wire: &[Vec<u8>]) -> Result<[Message<'_>; 6], &'static str> {
        if wire.len() == 6 && wire.iter().all(|x| x.len() == 1) {
            return Ok(std::array::from_fn(|i| Message::Scan(wire[i][0])));
        }
        if wire.len() != 12 {
            return Err("frame count");
        }
        let mut buckets: [[Words; 2]; 6] = [[&[]; 2]; 6];
        let mut counts = [0; 6];
        for packet in wire {
            let (&tag, body) = packet.split_first().ok_or("empty fragment")?;
            let t = usize::from(tag);
            let (words, tail) = body.as_chunks::<4>();
            if t >= 6 || !tail.is_empty() {
                return Err("fragment");
            }
            let slot = buckets[t].get_mut(counts[t]).ok_or("fragment counts")?;
            *slot = words;
            counts[t] += 1;
        }
        // Twelve accepted fragments with at most two per tag fill all slots.
        Ok(buckets.map(Message::External))
    }

    #[cfg(feature = "recycle")]
    fn receive<'a>(
        rx: &'a mut super::receiver::Receiver,
        feed: &mut super::receiver::Feed<'_>,
    ) -> Result<[Self::Message<'a>; 6], &'static str> {
        Self::decode(rx.retain(feed))
    }

    fn prepare(n: usize, checkpoint: bool) -> Self {
        Self(produce(n, checkpoint))
    }

    fn cells(&self) -> &[u64] {
        &self.0
    }

    fn apply(&mut self, width: usize, msg: &Message<'_>) -> bool {
        match msg {
            Message::Scan(0) => (),
            Message::Scan(s) => scan(&mut self.0, width, *s),
            Message::External([first, second]) => {
                let ids = positions([first, second]);
                if !ids.clone().all(|i| i < self.0.len()) {
                    return false;
                }
                if !first.is_empty() || !second.is_empty() {
                    once(&mut self.0, ids);
                }
            }
        }
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{Caller, Config, idiomatic::Owned, service, stream};

    #[test]
    fn reuse_after_consumption() {
        for (caller, slots) in [
            (Caller::Audit, 2),
            (Caller::Required, 1),
            (Caller::Early, 0),
        ] {
            let c = Config {
                width: 19,
                queries: 2,
                left: 1,
                caller,
                checkpoint: false,
            };
            let mut saved = Vec::new();
            for stride in [1, 0, 3, 255] {
                let wire = vec![vec![stride]; 6];
                let expected = service::<Owned, false>(c, &wire).unwrap();
                let actual = stream::<Borrowed, false, true>(c, &wire, &mut saved).unwrap();
                assert_eq!(actual.digest, expected.digest);
                assert_eq!(saved.len(), slots);
                for (j, old) in saved.iter().enumerate() {
                    let mut cells = produce(8 * c.width, false);
                    let updates = if caller == Caller::Audit { 2 * j } else { 5 };
                    if stride != 0 {
                        for _ in 0..updates {
                            scan(&mut cells, c.width, stride);
                        }
                    }
                    assert_eq!(old.cells(), cells);
                }
            }
        }
    }
}
