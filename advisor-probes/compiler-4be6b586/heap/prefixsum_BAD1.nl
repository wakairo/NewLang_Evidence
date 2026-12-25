fn sums(d: span<write,u32>, s: span<read,u8>) -> unit { loop (i = usize(0), t = u32(0)) { if (i < len(s)) { if (i < len(d)) { let low = t % u32(1000000); let u = low + u32(read(element(s, i))); store(element(d, i), u); continue(i + usize(1), u); } else { return unit; } } else { return unit; } } }
fn main() -> unit {
let a = Array<u8,3>{u8(7), u8(8), u8(9)};
let b = match try_heap_array<u32>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| loan_read(a) { |r| sums(array_span(w), array_span(r)) } };
let v = loan_read(b) { |x| release_heap(b); read(element(array_span(x), usize(2))) }; assert(v == u32(24)); release_heap(b);
 unit }
