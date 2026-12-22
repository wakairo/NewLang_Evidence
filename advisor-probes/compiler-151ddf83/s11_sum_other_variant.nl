sum R { A(u8), B(u8), }
fn f(x: u8, y: u8) -> u8 { let r = if (x < u8(9)) { R::A(x) } else { R::B(y) }; match r { A(v) => { v + u8(1) }, B(v) => { v + u8(1) }, } }
fn main() -> unit { let z = f(u8(3), u8(3)); unit }
