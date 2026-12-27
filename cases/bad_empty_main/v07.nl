struct Text { data: HeapArray<u8>, used: usize, other: usize }
fn update(p: ref<write,usize>, q: ref<write,usize>, s: span<read,u8>) -> u8 {
    if (read(p) < len(s)) {
        store(q, usize(50));
        read(element(s, read(p)))
    } else { u8(7) }
}
fn run(t: ref<write,Text>, same: bool) -> u8 {
    let s = array_span(t@data);
    if (same) { update(t@used, t@used, s) } else { update(t@used, t@other, s) }
}
fn main() -> unit { unit }
