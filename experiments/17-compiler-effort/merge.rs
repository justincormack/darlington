fn merge_ranges(ranges: &mut Vec<Range<u32>>) {
    // Like the original final check, reject unsorted or overlapping input.
    assert!(!ranges.is_empty());
    let mut last = 0;
    for read in 1..ranges.len() {
        let next = ranges[read].clone();
        assert!(ranges[last].end <= next.start);
        if ranges[last].end == next.start {
            ranges[last].end = next.end;
        } else {
            last += 1;
            ranges[last] = next;
        }
    }
    ranges.truncate(last + 1);
}
