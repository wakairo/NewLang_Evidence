fn f(x: u8, k: usize) -> u8 { let xs = Array<u8, 2>{u8(1), u8(2)}; loop (i = usize(0), j = usize(0), ok = usize(0) < usize(1)) { if (i < k) { if (ok) { let v = loan_read(xs) { |r| read(element(array_span(r), j)) }; unit } else { unit }; let g = j < usize(2); continue(i + usize(1), usize(9), g); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
