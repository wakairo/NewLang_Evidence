sum K { A, B }
sum S { N, V(usize) }
fn g(r: ref<write,S>, c: bool, s: K) -> usize { match r { N => { usize(0) }, V(p) => { match s { A => { let o = replace(r, S::N); unit }, B => { unit }, }; read(p) }, } }
fn main() -> unit { let t = S::V(usize(1)); let a = loan_write(t) { |w| g(w, true, K::A) }; unit }
