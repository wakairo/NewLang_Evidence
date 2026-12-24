fn f(a: span<write,u8>, b: span<read,u8>) -> u8 { if (len(a) < usize(2)) { return u8(0); } else { unit }; if (len(b) == usize(0)) { return u8(0); } else { unit }; store(element(a, usize(0)), u8(7)); store(element(a, usize(1)), u8(9)); let r = read(element(a, usize(0))); assert(r == u8(7)); let p = read(element(b, usize(0))); u8(1) / p }
fn main() -> unit { unit }
