struct O { a: bool, b: bool }
fn f(o: ref<write,O>) -> bool { store(o@a, true); true }
fn main() -> unit { let p = O { a: false, b: false }; let r = loan_write(p) { |x| f(x) }; unit }
