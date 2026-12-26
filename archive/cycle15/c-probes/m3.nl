fn work(d: HeapArray<u8>, n: usize) -> usize {
    loop (i = usize(0)) { if (i < n) {
      if (i == usize(3)) { release_heap(d); return i; } else { loan_write(d) { |w| let s = array_span(w); if (i < len(s)) { store(element(s, i), u8(0)) } else { unit } }; continue(i + usize(1)); }
    } else { release_heap(d); return n; } }
}
fn main() -> unit { unit }
