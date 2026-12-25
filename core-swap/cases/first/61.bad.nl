fn has_data(size: usize) -> bool {
    assert(size != usize(0));
    true
}
fn main() -> unit {
    let r = has_data(usize(1));
    unit
}
