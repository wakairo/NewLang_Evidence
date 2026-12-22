struct P { v: u8, n: u8 }
fn go(c: bool) -> P { let x = P { v: u8(7), n: u8(9) }; loan_write(x@v) { |w| if (c) { let o = replace(w, u8(5)); unit } else { unit } }; x }
fn main() -> unit { let a = go(true); let b = go(false); assert(a@v == u8(5)); assert(b@v == u8(7)); assert(a@n == u8(9)); unit }
