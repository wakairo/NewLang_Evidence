struct HeapArray<T> { a: T }
fn main() -> unit { let h = HeapArray<u8> { a: u8(1) }; let x = h@a; unit }
