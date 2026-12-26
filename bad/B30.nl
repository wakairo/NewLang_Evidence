struct Unsent { data: HeapArray<u8>, code: usize }
fn end(u: Unsent) -> usize {
    let Unsent { data, code } = u;
    release_heap(data);
    code
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let u = Unsent { data: d, code: usize(x) };
    let k = loan_read(u@data) { |r|
        let s = array_span(r);
        let c = end(u);
        if (c < len(s)) { c } else { len(s) }
    };
    k
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
