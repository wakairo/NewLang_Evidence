fn fill(s: span<write,u32>, w: usize, h: usize) -> unit { if (w > usize(1000)) { return unit; } else { unit }; if (h > usize(1000)) { return unit; } else { unit }; let area = w * h; if (len(s) != area) { return unit; } else { unit };
 loop (y = usize(0)) { if (y <= h) { let r = y * w; loop (x = usize(0)) { if (x < w) { let i = r + x; store(element(s, i), u32(1)); continue(x + usize(1)); } else { break unit; } }; continue(y + usize(1)); } else { return unit; } } }
fn main() -> unit {
let b = match try_heap_array<u32>(usize(12)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |q| fill(array_span(q), usize(4), usize(3)) }; release_heap(b);
 unit }
