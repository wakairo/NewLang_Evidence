sum U { A, B(u8) }
fn g(r: ref<write,U>, x: u8) -> u8 { let i = if (x < u8(1)) { u8(1) } else { x }; match r { A => { return u8(1); }, B(v) => { store(v, i) } }; u8(3) }
fn f(x: u8) -> u8 { let o = U::B(x); let z = loan_write(o) { |r| g(r, x) }; match o { A => { u8(1) }, B(v) => { u8(9) / v } } }
fn main() -> unit { unit }
