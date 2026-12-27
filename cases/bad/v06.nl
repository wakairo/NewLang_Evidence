struct Text { data: HeapArray<u8>, a: usize, b: usize }
fn exchange(x: ref<write,usize>, y: ref<write,usize>) -> unit { swap(x, y) }
fn fetch(t: ref<write,Text>) -> u8 {
    let s = array_span(t@data);
    if (read(t@a) < len(s)) {
        exchange(t@a, t@b);
        read(element(s, read(t@a)))
    } else { u8(1) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let t = Text { data: b, a: usize(1), b: usize(2) };
            let q = loan_write(t) { |w| fetch(w) };
            let Text { data, a, b: last } = t;
            release_heap(data)
        },
    }
}
