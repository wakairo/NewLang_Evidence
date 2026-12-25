fn f(p: ref<write,bool>) -> unit { store(p, true); unit }
fn main() -> unit { let p = false; loan_write(p) { |x| f(x) }; unit }
