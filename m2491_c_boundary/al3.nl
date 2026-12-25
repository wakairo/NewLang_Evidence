fn f(p: ref<read,usize>, q: ref<write,usize>, xs: ref<read,Array<u8,4>>) -> u8 {
    let k = read(p);
    if (k < usize(4)) {
        store(q, usize(99));
        read(element(array_span(xs), read(p)))
    } else { u8(0) }
}
fn main() -> unit { unit }
