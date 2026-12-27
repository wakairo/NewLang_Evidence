struct T { data: HeapArray<u8>, used: usize }
fn f(t: ref<read,T>) -> usize { read(t@used) + usize(1) }
fn main() -> unit { unit }
