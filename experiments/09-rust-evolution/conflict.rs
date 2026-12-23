// Negative control. A later use of a loan forbids refilling its slot.
fn main() {
    let mut slot = vec![1_u8, 2];
    let first = slot.as_slice();
    slot.clear();
    slot.extend_from_slice(&[9]);
    std::hint::black_box(first);
}
