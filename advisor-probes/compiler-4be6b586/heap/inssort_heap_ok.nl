fn ins(d: span<write,u8>, n: usize) -> unit { if (n >= len(d)) { return unit; } else { unit }; loop (i = n) { if (i >= len(d)) { return unit; } else { unit }; if (i > usize(0)) { let x = read(element(d, i - usize(1))); let y = read(element(d, i)); if (x > y) { store(element(d, i), x); store(element(d, i - usize(1)), y); continue(i - usize(1)); } else { return unit; } } else { return unit; } } }
fn f(d: span<write,u8>) -> unit { loop (i = usize(0)) { if (i < len(d)) { ins(d, i); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit {
let b = match try_heap_array<u8>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(9)) }; loan_write(b) { |w| f(array_span(w)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(2))) }; assert(v == u8(9)); release_heap(b);
 unit }
