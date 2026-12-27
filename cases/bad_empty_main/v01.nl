struct Text { data: HeapArray<u8>, used: usize }
fn push(t: ref<write,Text>, x: u8) -> bool {
    let out = array_span(t@data);
    if (read(t@used) < len(out)) {
        store(t@used, read(t@used) + usize(1));
        store(element(out, read(t@used)), x);
        true
    } else { false }
}
fn main() -> unit { unit }
