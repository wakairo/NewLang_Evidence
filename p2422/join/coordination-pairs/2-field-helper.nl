fn put(w: ref<write,u8>, c: bool) -> unit { if (c) { let o = replace(w, u8(5)); unit } else { unit } }
struct P { v: u8, n: u8 }
fn go(c: bool) -> P { let x = P { v: u8(7), n: u8(9) }; loan_write(x@v) { |w| put(w, c) }; x }
fn main() -> unit { let a = go(true); let b = go(false); assert(a@v == u8(5)); assert(b@v == u8(7)); assert(a@n == u8(9)); unit }
