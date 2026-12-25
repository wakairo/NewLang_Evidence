fn f(k: usize) -> Option<usize> { if (k < usize(5)) { Option<usize>::Some(k) } else { Option<usize>::None } }
fn main() -> unit { let r = f(usize(1)); match r { None => { unit }, Some(v) => { assert(v == usize(1)) }, }; unit }
