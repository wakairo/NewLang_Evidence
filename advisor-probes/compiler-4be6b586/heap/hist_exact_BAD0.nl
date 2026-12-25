fn hist(h: span<write,u32>, s: span<read,u8>) -> unit { if (len(h) != usize(255)) { return unit; } else { unit }; loop (i = usize(0)) { if (i < len(s)) { let k = usize(read(element(s, i))); let c = read(element(h, k)); if (c < u32(4000000)) { store(element(h, k), c + u32(1)) } else { unit }; continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit {
let a = Array<u8,4>{u8(7), u8(8), u8(7), u8(200)};
let b = match try_heap_array<u32>(usize(256)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| loan_read(a) { |r| hist(array_span(w), array_span(r)) } };
let v = loan_read(b) { |x| read(element(array_span(x), usize(7))) }; assert(v == u32(2)); release_heap(b);
 unit }
