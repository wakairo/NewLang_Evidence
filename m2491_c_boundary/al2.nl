fn f(p: ref<read,usize>, q: span<write,usize>, xs: span<read,u8>) -> u8 {
    if (usize(0) < len(q)) {
        let k = read(p);
        if (k < len(xs)) {
            store(element(q, usize(0)), usize(99));
            read(element(xs, read(p)))
        } else { u8(0) }
    } else { u8(0) }
}
fn main() -> unit { unit }
