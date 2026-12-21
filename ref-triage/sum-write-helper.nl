sum Sh { A(u8), B }
fn use(r: ref<write,Sh>) -> Sh { replace(r, Sh::B) }
fn main() -> unit { let x = Sh::A(u8(5)); let y = loan_write(x) { |r| use(r) }; y; unit }
