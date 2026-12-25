fn pick(w: span<write,usize>, r: span<read,usize>, table: span<read,u8>) -> u8 {
    if (usize(0) < len(w)) {
        if (usize(0) < len(r)) {
            let from = element(r, usize(0));
            let k = read(from);
            if (k < len(table)) {
                let to = element(w, usize(0));
                store(to, usize(9));
                let again = read(from);
                let e = element(table, again);
                read(e)
            } else {
                u8(253)
            }
        } else {
            u8(254)
        }
    } else {
        u8(255)
    }
}
fn main() -> unit {
    let index = Array<usize,2>{usize(1), usize(2)};
    let table = Array<u8,4>{u8(10), u8(20), u8(30), u8(40)};
    let v = loan_write(index) { |iw|
        loan_read(table) { |tr|
            let w = array_span(iw);
            let t = array_span(tr);
            pick(w, w, t)
        }
    };
    assert(v == u8(20));
    unit
}
