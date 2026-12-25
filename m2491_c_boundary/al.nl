fn f(p: span<read,usize>, q: span<write,usize>, xs: span<read,u8>) -> u8 {
    if (usize(0) < len(p)) { if (usize(0) < len(q)) {
        let k = read(element(p, usize(0)));
        if (k < len(xs)) {
            store(element(q, usize(0)), usize(99));
            read(element(xs, read(element(p, usize(0)))))
        } else { u8(0) }
    } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { unit }
