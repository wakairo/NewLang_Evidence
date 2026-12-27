struct Text { data: HeapArray<u8>, start: usize, count: usize }
fn tail(t: ref<write,Text>, skip: usize) -> usize {
    let s = array_span(t@data);
    if (read(t@start) <= len(s)) {
        store(t@start, skip);
        len(subspan(s, read(t@start), usize(0)))
    } else { usize(9) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let t = Text { data: b, start: usize(0), count: usize(0) };
            let q = loan_write(t) { |w| tail(w, usize(3)) };
            let Text { data, start, count } = t;
            release_heap(data)
        },
    }
}
