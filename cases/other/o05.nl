struct Cursor { data: HeapArray<u8>, pos: usize, line: u32, col: u32 }
fn next(c: ref<write,Cursor>) -> Option<u8> {
    let s = array_span(c@data);
    let p = read(c@pos);
    if (p < len(s)) {
        if (read(c@line) < u32(4000000000)) {
            if (read(element(s, p)) == u8(10)) {
                store(c@col, u32(0));
                store(c@pos, p + usize(1));
                store(c@line, read(c@line) + u32(1));
                Option<u8>::Some(u8(10))
            } else {
                store(c@pos, p + usize(1));
                Option<u8>::Some(read(element(s, p)))
            }
        } else { Option<u8>::None }
    } else { Option<u8>::None }
}
fn drain(c: ref<write,Cursor>) -> usize {
    loop (n = usize(0)) {
        match next(c) {
            None => { break n; },
            Some(x) => { if (n < usize(100)) { continue(n + usize(1)); } else { break n; } },
        }
    }
}
fn run() -> u32 {
    let b = match try_heap_array<u8>(usize(5)) { Some(v) => { v }, None => { return u32(0); } };
    loan_write(b) { |w|
        let s = array_span(w);
        store(element(s, usize(1)), u8(10));
        store(element(s, usize(4)), u8(10))
    };
    let c = Cursor { data: b, pos: usize(0), line: u32(1), col: u32(8) };
    let n = loan_write(c) { |w| drain(w) };
    let Cursor { data, pos, line, col } = c;
    release_heap(data);
    if (n == usize(5)) { if (pos == usize(5)) { if (col == u32(0)) { line } else { u32(50) } } else { u32(51) } } else { u32(52) }
}
fn main() -> unit {
    let a = run();
    assert(a == u32(3));
}
