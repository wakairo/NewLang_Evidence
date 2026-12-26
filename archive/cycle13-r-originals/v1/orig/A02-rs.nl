fn fill_bytes(s: span<write,u8>, x: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), x);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}
fn relay_call(s: span<write,u8>, x: u8) -> unit {
    fill_bytes(s, x)
}
fn main() -> unit {
    let e = Array<u8,0>{};
    loan_write(e) { |w| let s = array_span(w); relay_call(s, u8(9)) };
    let a = Array<u8,1>{u8(1)};
    loan_write(a) { |w| let s = array_span(w); relay_call(s, u8(9)) };
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(9));
    unit
}
