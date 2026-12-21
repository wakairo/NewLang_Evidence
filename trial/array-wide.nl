fn observe(input: ref<read,Array<u16,3>>) -> u16 {
    read(element(array_span(input), usize(1)))
}
fn revise(output: ref<write,Array<u16,3>>, value: u16) -> u16 {
    replace(element(array_span(output), usize(1)), value)
}

fn main() -> unit {
    let input = Array<u16,3>{u16(71), u16(23), u16(83)};
    let seen = loan_read(input) { |r| observe(r) };
    let old = loan_write(input) { |w| revise(w, u16(501)) };
    let current = loan_read(input) { |r| observe(r) };
    let left = loan_read(input) { |r| read(element(array_span(r), usize(0))) };
    let right = loan_read(input) { |r| read(element(array_span(r), usize(2))) };
    assert(seen == u16(23));
    assert(old == u16(23));
    assert(current == u16(501));
    assert(left == u16(71));
    assert(right == u16(83));
    unit
}
