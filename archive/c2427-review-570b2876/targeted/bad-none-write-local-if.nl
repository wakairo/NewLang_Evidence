sum K { A, B }
fn main() -> unit { let i = usize(0); let xs = Array<u8,2>{u8(1),u8(2)}; match try_allocate_one<u8>() { None => { let o = loan_write(i) { |w| replace(w, usize(9)) }; unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, }; let z = loan_read(xs) { |q| read(element(array_span(q), i)) }; unit }
