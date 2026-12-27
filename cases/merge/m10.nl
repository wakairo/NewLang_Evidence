fn run(small: bool, x: u8) -> u8 {
    let d = match try_heap_array<u8>(usize(8)) { Some(v) => { v }, None => { return u8(0); } };
    let chosen = if (small) {
        match try_heap_array<u8>(usize(4)) {
            None => { d },
            Some(other) => { release_heap(d); other },
        }
    } else { d };
    loan_write(chosen) { |w| store(element(array_span(w), usize(3)), x) };
    let same = if (x > u8(10)) { chosen } else {
        loan_write(chosen) { |w| store(element(array_span(w), usize(3)), u8(10)) };
        chosen
    };
    let v = loan_read(same) { |r| read(element(array_span(r), usize(3))) };
    release_heap(same);
    v
}
fn main() -> unit {
    let a = run(true, u8(50));
    assert(a == u8(50));
    let b = run(false, u8(50));
    assert(b == u8(50));
    let c = run(true, u8(2));
    assert(c == u8(10));
}
