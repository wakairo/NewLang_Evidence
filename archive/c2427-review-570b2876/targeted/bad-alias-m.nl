sum K { A, B }
fn g(a: ref<write,usize>, b: ref<write,usize>, c: bool, s: K, d: ref<read,Array<u8,2>>) -> u8 { let z = replace(a, usize(0)); match s { A => { let o = replace(b, usize(9)); unit }, B => { unit }, }; let i = read(a); read(element(array_span(d), i)) }
fn main() -> unit { let i = usize(0); let xs = Array<u8,2>{u8(1),u8(2)}; let v = loan_write(i) { |w| loan_read(xs) { |d| g(w, w, true, K::A, d) } }; unit }
