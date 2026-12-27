struct Text { data: HeapArray<u8>, start: usize, count: usize }
fn tail(t: ref<write,Text>, skip: usize) -> usize {
    let s = array_span(t@data);
    if (read(t@start) <= len(s)) {
        store(t@start, skip);
        len(subspan(s, read(t@start), usize(0)))
    } else { usize(9) }
}
fn main() -> unit { unit }
