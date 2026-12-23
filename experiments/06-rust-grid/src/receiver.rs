//! Two deliveries through six reusable slots. Only the transport sees the fixture.
use super::{Buckets, Grid, Report, decode};

pub struct Feed<'a> {
    remaining: &'a [Vec<u8>],
}

impl Feed<'_> {
    fn fill(&mut self, slots: &mut [Vec<u8>]) {
        let (delivery, rest) = self.remaining.split_at(slots.len());
        for (slot, packet) in slots.iter_mut().zip(delivery) {
            slot.clear();
            slot.extend_from_slice(packet);
        }
        self.remaining = rest;
    }
}

#[derive(Default)]
pub struct Receiver {
    // First six are optional retained storage. Only the last six receive packets.
    storage: [Vec<u8>; 12],
}

impl Receiver {
    pub fn read<'a, G: Grid>(
        &'a mut self,
        fixture: &[Vec<u8>],
    ) -> Result<[G::Message<'a>; 6], &'static str> {
        if !matches!(fixture.len(), 6 | 12) {
            return Err("frame count");
        }
        let mut feed = Feed { remaining: fixture };
        feed.fill(&mut self.storage[6..]);
        G::receive(self, &mut feed)
    }

    pub(super) fn materialise(&mut self, feed: &mut Feed<'_>) -> Result<[Report; 6], &'static str> {
        let slots = &mut self.storage[6..];
        if feed.remaining.is_empty() {
            return decode(slots);
        }
        let mut buckets = Buckets::default();
        buckets.append(slots)?;
        feed.fill(slots);
        buckets.append(slots)?;
        buckets.finish()
    }

    pub(super) fn retain(&mut self, feed: &mut Feed<'_>) -> &[Vec<u8>] {
        if feed.remaining.is_empty() {
            return &self.storage[6..];
        }
        let (first, slots) = self.storage.split_at_mut(6);
        first.clone_from_slice(slots);
        feed.fill(slots);
        &self.storage
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::borrowed::{Borrowed, Message, positions};

    #[test]
    fn messages_outlive_fixture_and_refill_discards_old_tail() {
        let mut receiver = Receiver::default();
        for n in [15, 2, 0] {
            let reports = {
                let mut packets: Vec<_> = (0..6).chain(0..6).map(|t| vec![t]).collect();
                for i in 0..n {
                    packets[0].extend(u32::to_le_bytes(i));
                }
                packets[6].extend(42u32.to_le_bytes());
                receiver.read::<Borrowed>(&packets).unwrap()
            };
            let Message::External(pair) = reports[0] else {
                panic!()
            };
            assert!(positions(pair).eq((0..n as usize).chain([42])));
        }
    }
}
