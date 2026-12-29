fn checked_identity(value: usize) -> usize {
    assert(value == usize(3));
    value
}
fn add_after_join(skip: bool, value: usize) -> usize {
    if (skip || checked_identity(value) == usize(3)) { unit } else { unit };
    value + usize(1)
}
fn main() -> unit { unit }
