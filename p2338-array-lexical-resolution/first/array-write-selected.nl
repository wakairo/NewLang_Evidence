fn update(input: Array<u8,2>, chosen: bool) -> Array<u8,2> {
    let copy = input;
    let incoming = if (chosen) { u8(72) } else { u8(79) };
    loan_write(copy) { |root|
        replace(element(array_span(root), usize(1)), incoming);
        unit
    };
    copy
}

fn main() -> unit {
    let original = Array<u8,2>{u8(31), u8(54)};
    let left = update(original, u8(1) == u8(1));
    let right = update(original, u8(0) == u8(1));
    let first = loan_read(left) { |root| read(element(array_span(root), usize(1))) };
    let second = loan_read(right) { |root| read(element(array_span(root), usize(1))) };
    let sibling = loan_read(right) { |root| read(element(array_span(root), usize(0))) };
    let prior = loan_read(original) { |root| read(element(array_span(root), usize(1))) };
    assert(first == u8(72));
    assert(second == u8(79));
    assert(sibling == u8(31));
    assert(prior == u8(54));
    unit
}
