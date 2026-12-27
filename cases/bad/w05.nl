fn copy_all(to: span<write,u8>, from: span<read,u8>) -> unit {
    copy_elements(to, from)
}
fn run() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let b = Array<u8,3>{u8(0), u8(0), u8(0)};
    let c = Array<u8,2>{u8(0), u8(0)};
    loan_read(a) { |r|
        loan_write(b) { |w| copy_all(array_span(w), array_span(r)) };
        loan_write(c) { |w| copy_all(array_span(w), array_span(r)) }
    }
}
fn main() -> unit {
    run()
}
