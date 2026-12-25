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
    let b = Array<u8,3>{u8(7), u8(8), u8(9)};
    let n = loan_write(a) { |w|
        loan_read(b) { |r|
            let d = array_span(w);
            let s = array_span(r);
            copy_forward(d, s)
        }
    };
    assert(n == usize(3));
    let a0 = at4(a, usize(0));
    let a1 = at4(a, usize(1));
    let a2 = at4(a, usize(2));
    let a3 = at4(a, usize(3));
    assert(a0 == u8(7));
    assert(a1 == u8(8));
    assert(a2 == u8(9));
    assert(a3 == u8(4));
    unit
}
