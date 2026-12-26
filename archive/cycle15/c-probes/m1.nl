fn work(d: HeapArray<u8>, n: usize) -> HeapArray<u8> {
    loop (i = usize(0)) { if (i < n) {
      if (i == usize(3)) { return d; } else { loan_write(d) { |w| let s = array_span(w); if (i < len(s)) { store(element(s, i), u8(0)) } else { unit } }; continue(i + usize(1)); }
    } else { return d; } }
}
fn main() -> unit { unit }
