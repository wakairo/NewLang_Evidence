struct V { data: HeapArray<u8>, used: usize } fn f(d: V, n: usize) -> V { loop (i = usize(0), a = d) { if (i < n) { continue(i + usize(1), a); } else { break a; } } } fn main() -> unit { unit }
