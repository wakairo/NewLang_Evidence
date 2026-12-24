fn f(a: span<write,u8>, b: span<read,u8>) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; if (len(b) == usize(0)) { return u8(0); } else { unit }; let o = read(element(b, usize(0))); store(element(a, usize(0)), u8(7)); let p = read(element(b, usize(0))); p - o }
fn main() -> unit { unit }
