fn f(b: HeapArray<u8>) -> Option<HeapArray<u8>> { loan_write(b) { |w| Option<HeapArray<u8>>::Some(b) } }
fn main() -> unit { unit }
