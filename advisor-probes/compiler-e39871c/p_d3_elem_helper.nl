fn bump(p: ref<write,u8>) -> unit { store(p, u8(7)) }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let u = loan_write(a) { |w| bump(element(array_span(w), usize(2))) }; let z = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; assert(z == u8(7)); unit }
