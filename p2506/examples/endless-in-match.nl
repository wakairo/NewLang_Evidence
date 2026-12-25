fn f(n: usize) -> usize {
    match Option<usize>::Some(n) { None => { usize(0) }, Some(w) => { loop (p = n) { continue(p); } }, }
}
fn main() -> unit { let r = f(usize(1)); unit }
