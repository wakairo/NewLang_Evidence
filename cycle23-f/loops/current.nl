struct Cell { left: u8, right: u8 }
fn repeated() -> usize {
    let cell = Cell { left: u8(17), right: u8(91) };
    let result = loop (i = usize(0)) {
        if (i < usize(3)) {
            let previous = loan_write(cell@left) { |w| replace(w, u8(36)) };
            continue(i + usize(1));
        } else { break i; }
    };
    let now = cell@left;
    let unaffected = cell@right;
    assert(now == u8(36));
    assert(unaffected == u8(91));
    result
}
fn through() -> usize { repeated() }
fn main() -> unit {
    let a = through();
    assert(a == usize(3));
}
