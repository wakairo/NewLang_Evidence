fn step(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { let v = read(element(s, i)); let m = v % u8(100); store(element(d, i), m + u8(1)); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn main() -> unit {
let a = match try_heap_array<u8>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
let b = match try_heap_array<u8>(usize(3)) { None => { release_heap(a); return unit; }, Some(g) => { g }, };
loop (k = usize(0)) { if (k < usize(4)) { loan_write(b) { |w| loan_read(a) { |r| step(array_span(w), array_span(r)) } }; loan_write(a) { |w| loan_read(b) { |r| step(array_span(w), array_span(r)) } }; continue(k + usize(1)); } else { break unit; } };
let v = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; assert(v == u8(8)); release_heap(b); release_heap(a);
 unit }
