fn row(s: span<write,u8>, y: usize) -> unit { loop (x = usize(0)) { if (x < len(s)) { store(element(s, x), u8(1)); continue(x + usize(1)); } else { return unit; } } }
fn all(s: span<write,u8>) -> unit { loop (y = usize(0)) { if (y < usize(4)) { row(s, y); continue(y + usize(1)); } else { return unit; } } }
fn main() -> unit { let b = match try_heap_array<u8>(usize(1)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| all(array_span(w)) }; release_heap(b); unit }
