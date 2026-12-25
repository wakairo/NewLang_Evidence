struct Window { start: usize, room: usize }
fn pick(a: Array<u8,8>, off: usize, i: usize) -> u8 {
    if (off <= usize(8)) {
        let space = usize(8) - off;
        let w = Window { start: off, room: space };
        let start = w@start;
        let k = start + i;
        loan_read(a) { |r|
            let s = array_span(r);
            let e = element(s, k);
            read(e)
        }
    } else {
        u8(255)
    }
}
fn main() -> unit {
    let a = Array<u8,8>{u8(10), u8(11), u8(12), u8(13), u8(14), u8(15), u8(16), u8(17)};
    let v0 = pick(a, usize(3), usize(2));
    assert(v0 == u8(15));
    unit
}
