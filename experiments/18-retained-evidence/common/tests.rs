mod update;
use update::apply;
#[test]
fn delivery() {
    let mut v = [9, 3, 7, 2];
    assert!(apply(&mut v, &[3, 1, 2]));
    assert_eq!(v, [9, 4, 8, 3]);
}
#[test]
fn empty() {
    assert!(apply(&mut [], &[]));
}
#[test]
fn bad() {
    assert!(!apply(&mut [1, 2], &[2]));
}
