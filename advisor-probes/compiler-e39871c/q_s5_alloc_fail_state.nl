fn f(a: ref<read,Array<u8,4>>) -> u8 { let i = usize(1); let u = loan_write(i) { |w| match try_allocate_one<u8>() { None => { store(w, usize(6)) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, } }; read(element(array_span(a), i)) }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(a) { |r| f(r) }; unit }
