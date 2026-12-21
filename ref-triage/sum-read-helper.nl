sum Sh { A(u8), B }
fn use(r: ref<read,Sh>) -> Sh { read(r) }
fn main() -> unit { let x = Sh::A(u8(5)); let y = loan_read(x) { |r| use(r) }; y; unit }
