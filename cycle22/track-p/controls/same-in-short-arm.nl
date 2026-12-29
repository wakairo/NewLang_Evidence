fn checked_identity(value: usize) -> usize {
    assert(value == usize(3));
    value
}
fn keep_original(skip: bool, value: usize) -> usize {
    if (skip || checked_identity(value) == usize(3)) { unit } else { unit };
    value
}
fn main() -> unit {
    let untouched = keep_original(true, usize(18446744073709551615));
    let entered = keep_original(false, usize(3));
    assert(untouched == usize(18446744073709551615));
    assert(entered == usize(3));
    unit
}
