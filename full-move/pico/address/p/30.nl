// 30 place of a in b, no test
fn f(a: span<read,u8>, b: span<read,u8>, at: usize) -> u8 {
    if (at < len(a)) { read(element(b, at)) } else { u8(0) }
}
fn main() -> unit { unit }
