fn at(s: span<read,u32>, w: usize, x: usize, y: usize) -> u32 { if (w > usize(1000)) { return u32(0); } else { unit }; if (y > usize(1000)) { return u32(0); } else { unit }; if (x > usize(1000)) { return u32(0); } else { unit }; let r = y * w; let i = r + x; if (i < len(s)) { read(element(s, i)) } else { u32(0) } }
fn main() -> unit {
let b = match try_heap_array<u32>(usize(12)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| store(element(array_span(w), usize(6)), u32(9)) }; let v = loan_read(b) { |r| at(array_span(r), usize(4), usize(2), usize(1)) }; assert(v == u32(9)); release_heap(b);
 unit }
