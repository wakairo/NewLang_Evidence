fn push(h: HeapArray<u8>, c: u8) -> HeapArray<u8> { h }
fn go(h: HeapArray<u8>, n: usize) -> HeapArray<u8> {
  loop (i = usize(0), g = h) { if (i < n) { let k = push(g, u8(1)); continue(i + usize(1), k); } else { break g; } }
}
fn main() -> unit { unit }
