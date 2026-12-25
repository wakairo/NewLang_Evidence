fn rev(s: span<write,u8>) -> unit { let n = len(s); loop (i = usize(0)) { let h = n / usize(2); if (i < h) { let t = n - usize(1); if (i <= t) { let j = t - i; let x = read(element(s, i)); let y = read(element(s, j)); store(element(s, i), y); store(element(s, j), x); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn main() -> unit {
let b = match try_heap_array<u8>(usize(5)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(9)) }; loan_write(b) { |w| rev(array_span(w)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(4))) }; assert(v == u8(9)); release_heap(b);
 unit }
