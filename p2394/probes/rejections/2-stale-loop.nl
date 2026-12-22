sum S { A, B(u8), C }
fn main() -> unit { let s = S::B(u8(5)); let g = u8(1); let v = loan_read(s) { |r| let q = loop (i = usize(0)) { match r { A => { break u8(1); }, B(p) => { break p; }, C => { break u8(3); }, } }; read(q) }; unit }
