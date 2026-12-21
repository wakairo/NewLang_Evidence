fn first(input: ref<read,Array<u8,3>>) -> u8 {
    read(element(array_span(input), usize(0)))
}
fn main() -> unit {
    let array = Array<u8,3>{u8(25), u8(39), u8(51)};
    let actual = loan_read(array) { |r| first(r) };
    assert(actual == u8(25));
    unit
}
