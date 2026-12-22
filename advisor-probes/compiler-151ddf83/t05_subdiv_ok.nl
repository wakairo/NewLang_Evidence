sum R { A(u8), N, }
fn g(n: u8) -> R { if (u8(100) < n) { let k = n - u8(100); R::A(k) } else { R::N } }
fn f(n: u8) -> u8 { match g(n) { A(k) => { u8(200) / k }, N => { u8(0) }, } }
fn main() -> unit { let z = f(u8(150)); assert(z == u8(4)); unit }
