fn read_via(target: ref<read,usize>) -> usize {
    read(target)
}
fn main() -> unit {
    let cell = usize(6);
    let current = loan_read(cell) { |r| read_via(r) };
    assert(current == usize(6));
    unit
}
