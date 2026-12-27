struct Text { data: HeapArray<u8>, used: usize }
fn window(t: ref<read,Text>, from: usize, count: usize) -> usize {
    let s = array_span(t@data);
    len(subspan(s, from, count))
}
fn run(b: HeapArray<u8>) -> usize {
    let t = Text { data: b, used: usize(0) };
    let x = loan_read(t) { |r| window(r, usize(2), usize(6)) };
    let y = loan_read(t) { |r| window(r, usize(3), usize(6)) };
    let Text { data, used } = t;
    release_heap(data);
    if (x < y) { x } else { y }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(b) => { let v = run(b); },
    }
}
