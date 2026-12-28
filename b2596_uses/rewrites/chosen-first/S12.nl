fn write_carry(cells: span<write,u8>, at: usize, carry: u32) -> Option<usize> {
    if (carry == u32(0)) { return Option<usize>::Some(at); } else { };
    if (at >= len(cells)) { return Option<usize>::None; } else { };
    store(element(cells, at), u8(carry % u32(10)));
    write_carry(cells, at + usize(1), carry / u32(10))
}
fn multiply_small(cells: span<write,u8>, used: usize, factor: u8) -> Option<usize> {
    if (used > len(cells)) { return Option<usize>::None; } else { };
    let carry = loop (i = usize(0), carry = u32(0)) {
        if (i >= used) { break carry; } else { };
        assert(carry < u32(256));
        let wide = u32(read(element(cells, i))) * u32(factor) + carry;
        store(element(cells, i), u8(wide % u32(10)));
        continue(i + usize(1), wide / u32(10));
    };
    write_carry(cells, used, carry)
}
fn describe_digits(digits: span<write,u8>, n: u8) -> Option<DigitReport> {
    let used = match factorial(digits, n) { None => { return Option<DigitReport>::None; }, Some(x) => { x }, };
    if (used > len(digits)) { return Option<DigitReport>::None; } else { };
    Option<DigitReport>::Some(DigitReport { digits: used, digit_sum: sum_digits(subspan(digits, usize(0), used)) })
}
fn describe_factorial(n: u8, room: usize) -> Option<DigitReport> {
    let cells = match try_heap_array<u8>(room) { None => { return Option<DigitReport>::None; }, Some(x) => { x }, };
    let answer = loan_write(cells) { |w| describe_digits(array_span(w), n) };
    release_heap(cells);
    answer
}
