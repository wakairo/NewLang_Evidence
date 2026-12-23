fn f(n: usize) -> u8 { let work = Array<u8,1>{u8(1)}; loan_write(work) { |w| let s = array_span(w);
 let c = loop (i = n) { if (i == usize(0)) { continue(usize(1)); } else { let old = replace(element(s, usize(0)), u8(3)); if (old == u8(2)) { break read(element(s, usize(0))) == u8(3); } else { break n == n; } } }; if (c) { u8(1) } else { u8(0) } } }
fn main() -> unit { let a = f(usize(0)); unit }
