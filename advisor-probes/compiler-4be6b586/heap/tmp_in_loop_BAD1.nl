fn main() -> unit {
loop (k = usize(0)) { if (k < usize(4)) { match try_heap_array<u8>(k) { None => { return unit; }, Some(b) => { loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(1)) }; release_heap(b) }, }; continue(k + usize(1)); } else { break unit; } };
 unit }
