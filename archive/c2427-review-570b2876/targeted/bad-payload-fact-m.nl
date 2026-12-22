sum K { A, B }
sum S { N, V(usize) }
fn g(r: ref<write,S>, c: bool, s: K, d: ref<read,Array<u8,2>>) -> u8 { match r { N => { u8(0) }, V(p) => { let z = replace(p, usize(0)); match s { A => { let o = replace(p, usize(9)); unit }, B => { unit }, }; let i = read(p); read(element(array_span(d), i)) }, } }
fn main() -> unit { unit }
