//! Experiment 07. Keep the two fragments in the caller's immutable buffers.
use super::Grid;
use super::idiomatic::{once, produce, scan};

#[derive(Clone)]
pub struct Borrowed(Vec<u64>);

type Words<'a> = &'a [[u8; 4]];

pub enum Message<'a> {
    Scan(u8),
    External([Words<'a>; 2]),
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
                let ids = first
                    .iter()
                    .chain(second.iter())
                    .map(|&x| u32::from_le_bytes(x) as usize);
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
