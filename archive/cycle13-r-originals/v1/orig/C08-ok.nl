fn edge_sum(s: span<read,u16>) -> u32 {
    let n = len(s);
    if (n >= usize(4)) {
        let a = read(element(s, usize(0)));
        let z = read(element(s, usize(3)));
        u32(a) + u32(z)
    } else {
        u32(0)
    }
}

fn measure(v: Array<u16,4>) -> u32 {
    let total = loan_read(v) { |r|
        let s = array_span(r);
        edge_sum(s)
    };
    total
}
fn main() -> unit {
    let a = Array<u16,4>{u16(65535), u16(1), u16(2), u16(65535)};
    let x = measure(a);
    assert(x == u32(131070));
    unit
}
