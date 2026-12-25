fn copy_forward(d: span<write,u8>, s: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(d)) {
            if (i < len(s)) {
                let from = element(s, i);
                let x = read(from);
                let to = element(d, i);
                store(to, x);
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break i;
        }
    }
}
fn at4(a: Array<u8,4>, i: usize) -> u8 {
    loan_read(a) { |r|
        let s = array_span(r);
        if (i < len(s)) {
            let e = element(s, i);
            read(e)
        } else {
            u8(255)
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    let n = loan_write(a) { |w|
        let whole = array_span(w);
        let d = subspan(whole, usize(0), usize(2));
        let s = subspan(whole, usize(2), usize(2));
        copy_forward(d, s)
    };
    assert(n == usize(2));
    let a0 = at4(a, usize(0));
    let a1 = at4(a, usize(1));
    let a2 = at4(a, usize(2));
    let a3 = at4(a, usize(3));
    assert(a0 == u8(3));
    assert(a1 == u8(4));
    assert(a2 == u8(3));
    assert(a3 == u8(4));
    unit
}
