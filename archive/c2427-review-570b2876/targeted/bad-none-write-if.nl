sum K { A, B }
fn f(w: ref<write,usize>) -> unit { match try_allocate_one<u8>() { None => { let o = replace(w, usize(9)); unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, } }
fn main() -> unit { let i = usize(0); let xs = Array<u8,2>{u8(1),u8(2)}; loan_write(i) { |w| f(w) }; let z = loan_read(xs) { |q| read(element(array_span(q), i)) }; unit }
