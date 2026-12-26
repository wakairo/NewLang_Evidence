fn f(d: HeapArray<u8>, n: usize) -> unit { loop (i = usize(0), a = d) { if (i < n) { continue(i + usize(1), a); } else { release_heap(a); break unit; } } } fn main() -> unit { unit }
