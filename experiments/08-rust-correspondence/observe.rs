// Compiled only in the private Cargo copy. One case per line, no transport in common
// with the Lean adapter. The first field is width. A dash is an empty packet.
use activity_grid::{
    Grid, Report,
    borrowed::{Borrowed, Message, positions},
    idiomatic::Owned,
    matched::Native,
};
use std::io::{self, BufRead};

fn materialised(msg: &Report) -> String {
    match msg {
        Report::Scan(s) => s.to_string(),
        Report::External(ids) => format!("{ids:?}"),
    }
}

fn borrowed(msg: &Message<'_>) -> String {
    match msg {
        Message::Scan(s) => s.to_string(),
        Message::External(parts) => format!("{:?}", positions(*parts).collect::<Vec<_>>()),
    }
}

fn observe<G: Grid>(
    w: usize,
    packets: &[Vec<u8>],
    show: impl Fn(&G::Message<'_>) -> String,
) -> String {
    let frames = match G::decode(packets) {
        Ok(frames) => frames,
        Err(e) => return format!("{e:?}"),
    };
    let reports = frames.iter().map(show).collect::<Vec<_>>().join(",");
    let mut grid = G::prepare(w * 8, false);
    let mut steps = Vec::new();
    for msg in &frames {
        let ok = grid.apply(w, msg);
        steps.push(format!("[{ok},{:?}]", grid.cells()));
    }
    format!("[[{reports}],[{}]]", steps.join(","))
}

fn packet(s: &str) -> Vec<u8> {
    if s == "-" {
        return vec![];
    }
    assert!(s.len().is_multiple_of(2));
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap())
        .collect()
}

fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let mut fields = line.split_whitespace();
        let w = fields.next().unwrap().parse().unwrap();
        let packets: Vec<_> = fields.map(packet).collect();
        println!(
            "[{},{},{}]",
            observe::<Native>(w, &packets, materialised),
            observe::<Owned>(w, &packets, materialised),
            observe::<Borrowed>(w, &packets, borrowed)
        );
    }
}
