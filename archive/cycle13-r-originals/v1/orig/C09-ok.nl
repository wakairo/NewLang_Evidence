struct Cursor { at: usize, wrote: usize }

fn append_twice(out: span<write,u8>, cur: ref<write,Cursor>, x: u8) -> bool {
    let first = read(cur@at);
    if (first < len(out)) {
        store(element(out, first), x);
        store(cur@at, first + usize(1));
        let second = read(cur@at);
        if (second < len(out)) {
            store(element(out, second), x);
            store(cur@at, second + usize(1));
            true
        } else {
            false
        }
    } else {
        false
    }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(0), u8(0), u8(0)};
    let k = Cursor { at: usize(0), wrote: usize(0) };
    let p = loan_write(a) { |w| loan_write(k) { |q| append_twice(array_span(w), q, u8(6)) } };
    assert(p);
    let t = loan_write(a) { |w| loan_write(k) { |q| append_twice(array_span(w), q, u8(7)) } };
    let t_n = if (t) { u8(1) } else { u8(0) };
    assert(t_n == u8(0));
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(6));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == u8(6));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == u8(7));
    unit
}
