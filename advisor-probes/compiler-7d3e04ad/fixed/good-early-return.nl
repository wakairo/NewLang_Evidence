struct N { k: u8, next: Option<ptr<N>> }
fn f0(p: ptr<N>, o: Option<ptr<N>>, c: bool, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); let o1 = replace(w@next, Option<ptr<N>>::Some(p)); match read(w@next) { None => { match o { None => { unit }, Some(n3) => { if (c) { return unit; } else { unit }; unit }, }; unit }, Some(n1) => { unit }, }; unit }
fn main() -> unit { unit }
