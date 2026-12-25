fn f(q: HeapArray<u8>) -> unit { let z = u8(1); loan_write(z) { |w| release_heap(q); unit } } fn main() -> unit { unit }
