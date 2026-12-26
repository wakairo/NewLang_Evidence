struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn work(d: HeapArray<u8>, x: u8) -> Option<Pair> {
    match try_heap_array<u8>(usize(8)) {
        None => { return Option<Pair>::None; },
        Some(e) => { return Option<Pair>::Some(Pair { a: d, b: e }); },
    }
}
fn main() -> unit { unit }
