sum K { A, B }
fn f(w: ref<write,usize>, c: bool, s: K) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); match s { A => { let o = replace(w, usize(9)); return unit; }, B => { unit }, } }, } }
fn main() -> unit { let i = usize(0); let xs = Array<u8,2>{u8(1),u8(2)}; loan_write(i) { |w| f(w, true, K::A) }; let z = loan_read(xs) { |q| read(element(array_span(q), i)) }; unit }
