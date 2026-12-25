fn compare(a: span<read,u8>, b: span<read,u8>, n: usize) -> Option<i32> {
    loop (i = usize(0)) {
        if (i < n) {
            if (i < len(a) && i < len(b)) {
                let ea = element(a, i);
                let eb = element(b, i);
                let x = read(ea);
                let y = read(eb);
                if (x == y) {
                    continue(i + usize(1));
                } else {
                    let order = if (x < y) { i32(-1) } else { i32(1) };
                    return Option<i32>::Some(order);
                }
            } else {
                return Option<i32>::None;
            }
        } else {
            break Option<i32>::Some(i32(0));
        }
    }
}
fn code(o: Option<i32>) -> i32 {
    match o {
        Some(v) => { v },
        None => { i32(99) },
    }
}
fn run(p: Array<u8,3>, q: Array<u8,3>, n: usize) -> i32 {
    loan_read(p) { |rp|
        loan_read(q) { |rq|
            let a = array_span(rp);
            let b = array_span(rq);
            code(compare(a, b, n))
        }
    }
}
fn main() -> unit {
    let p = Array<u8,3>{u8(1), u8(2), u8(200)};
    let q = Array<u8,3>{u8(1), u8(2), u8(3)};
    let more = run(p, q, usize(3));
    let less = run(q, p, usize(3));
    let prefix = run(p, q, usize(2));
    let zero = run(p, q, usize(0));
    let short = run(p, p, usize(4));
    assert(more == i32(1));
    assert(less == i32(-1));
    assert(prefix == i32(0));
    assert(zero == i32(0));
    assert(short == i32(99));
    unit
}
