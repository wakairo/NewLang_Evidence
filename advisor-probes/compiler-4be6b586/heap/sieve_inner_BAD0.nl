fn mark(s: span<write,bool>, p: usize) -> unit { if (p == usize(0)) { return unit; } else { unit }; loop (i = p) { if (p < len(s)) { store(element(s, i), true); if (p > usize(1000000)) { return unit; } else { unit }; if (i > usize(1000000)) { return unit; } else { unit }; continue(i + p); } else { return unit; } } }
fn main() -> unit {
let b = match try_heap_array<bool>(usize(30)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |q| mark(array_span(q), usize(3)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(27))) }; assert(v); release_heap(b);
 unit }
