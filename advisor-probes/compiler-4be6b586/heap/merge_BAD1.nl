fn merge(d: span<write,u8>, a: span<read,u8>, b: span<read,u8>) -> unit { loop (i = usize(0), j = usize(0), k = usize(0)) { if (k >= len(d)) { return unit; } else { unit };
 if (i < len(a)) { let x = read(element(a, i)); if (j <= len(b)) { let y = read(element(b, j)); if (x <= y) { store(element(d, k), x); continue(i + usize(1), j, k + usize(1)); } else { store(element(d, k), y); continue(i, j + usize(1), k + usize(1)); } } else { store(element(d, k), x); continue(i + usize(1), j, k + usize(1)); } } else { if (j < len(b)) { store(element(d, k), read(element(b, j))); continue(i, j + usize(1), k + usize(1)); } else { return unit; } } } }
fn main() -> unit {
let a = Array<u8,2>{u8(1), u8(5)}; let c = Array<u8,3>{u8(2), u8(3), u8(9)};
let t = match try_heap_array<u8>(usize(5)) { None => { return unit; }, Some(g) => { g }, };
loan_write(t) { |w| loan_read(a) { |x| loan_read(c) { |y| merge(array_span(w), array_span(x), array_span(y)) } } }; let v = loan_read(t) { |r| read(element(array_span(r), usize(3))) }; assert(v == u8(5)); release_heap(t);
 unit }
