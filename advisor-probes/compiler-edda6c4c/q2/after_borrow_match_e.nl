struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: usize) -> usize { let w = S::B(u8(3)); loan_read(w) { |r| match r { A => { unit }, B(x) => { let y = read(x); unit }, } }; let out = loop (i = usize(0)) { if (i < n) {   continue(i + usize(1)); } else { break i; } };  out }
fn main() -> unit { let out = f(usize(3)); let w = out; unit }
