// 14 span from an if
fn f(a: span<read,u8>, b: span<read,u8>, c: bool) -> usize {
    let s = if (c) { a } else { b };
    len(s)
}
fn main() -> unit { unit }
