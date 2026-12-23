fn f(n: usize) -> usize { let c = usize(0); loop (i = usize(0)) { if (i < n) { let x = c; if (x < usize(9)) { loan_write(c) { |r| store(r, x + usize(1)) }; unit } else { unit }; continue(i + usize(1)); } else { break unit; } }; c }
fn main() -> unit { let z = f(usize(4)); assert(z == usize(4)); unit }
