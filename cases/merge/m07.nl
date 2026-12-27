struct Line { bytes: HeapArray<u8>, used: usize }
fn push(t: ref<write,Line>, x: u8) -> bool {
    let out = array_span(t@bytes);
    let at = read(t@used);
    if (at < len(out)) {
        store(element(out, at), x);
        store(t@used, at + usize(1));
        true
    } else { false }
}
fn quote(t: Line, wanted: bool, mark: u8) -> Line {
    if (wanted) {
        let ok = loan_write(t) { |w| push(w, mark) };
        t
    } else { t }
}
fn finish(t: Line) -> usize {
    let Line { bytes, used } = t;
    release_heap(bytes);
    used
}
fn run(wanted: bool) -> usize {
    let b = match try_heap_array<u8>(usize(3)) { Some(v) => { v }, None => { return usize(99); } };
    let t = Line { bytes: b, used: usize(0) };
    let opened = quote(t, wanted, u8(34));
    let ok = loan_write(opened) { |w| push(w, u8(120)) };
    let closed = quote(opened, wanted, u8(34));
    finish(quote(closed, wanted, u8(10)))
}
fn main() -> unit {
    let a = run(true);
    assert(a == usize(3));
    let b = run(false);
    assert(b == usize(1));
}
