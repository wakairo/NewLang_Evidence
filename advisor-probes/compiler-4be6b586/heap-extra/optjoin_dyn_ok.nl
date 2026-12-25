fn f(k: usize) -> Option<usize> { if (k < usize(5)) { Option<usize>::Some(k) } else { Option<usize>::None } }
fn g(k: usize) -> usize { let r = f(k); match r { None => { usize(0) }, Some(v) => { v }, } }
fn main() -> unit { let r = g(usize(1)); assert(r == usize(1)); unit }
