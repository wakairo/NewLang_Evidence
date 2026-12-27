fn at(s: span<read,u8>, i: usize) -> u8 {
    read(element(s, i))
}
fn run() -> u8 {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    loan_read(a) { |r|
        let s = array_span(r);
        let x = at(s, usize(3));
        let y = at(s, usize(4));
        if (x < y) { x } else { y }
    }
}
fn main() -> unit {
    let v = run();
}
