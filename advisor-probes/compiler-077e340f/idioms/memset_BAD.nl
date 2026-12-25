fn f(d: span<write,u8>, x: u8) -> unit { loop (i = usize(0)) { if (i <= len(d)) { store(element(d, i), x); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { let b = Array<u8,5>{u8(0), u8(0), u8(0), u8(0), u8(0)}; loan_write(b) { |q| f(array_span(q), u8(7)) }; let y = loan_read(b) { |r| read(element(array_span(r), usize(4))) }; assert(y == u8(7));  unit }
