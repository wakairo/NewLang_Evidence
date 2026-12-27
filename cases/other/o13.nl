fn run(d: u8) -> u8 {
    let a = Array<u8,4>{d, u8(0), u8(0), u8(0)};
    let r = loan_write(a) { |w|
        let s = array_span(w);
        if (read(element(s, usize(0))) != u8(0)) {
            store(element(s, usize(1)), u8(90));
            store(element(s, usize(3)), u8(0));
            read(element(s, usize(1))) / read(element(s, usize(0)))
        } else { u8(7) }
    };
    r
}
fn main() -> unit {
    let a = run(u8(9));
    assert(a == u8(10));
    let b = run(u8(0));
    assert(b == u8(7));
}
