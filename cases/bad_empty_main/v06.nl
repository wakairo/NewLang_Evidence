struct Text { data: HeapArray<u8>, a: usize, b: usize }
fn exchange(x: ref<write,usize>, y: ref<write,usize>) -> unit { swap(x, y) }
fn fetch(t: ref<write,Text>) -> u8 {
    let s = array_span(t@data);
    if (read(t@a) < len(s)) {
        exchange(t@a, t@b);
        read(element(s, read(t@a)))
    } else { u8(1) }
}
fn main() -> unit { unit }
