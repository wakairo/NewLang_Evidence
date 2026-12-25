fn g(h: HeapArray<u8>) -> HeapArray<u8> { let k = loan_write(h) { |w| loan_read(h) { |r| len(array_span(r)) } }; h } fn main() -> unit { unit }
