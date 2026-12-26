struct S { d: HeapArray<u8>, n: usize }
fn f(s: S) -> usize { let r = { let S { d, n } = s; release_heap(d); n / usize(2) } + usize(1); r }
fn main() -> unit { unit }
