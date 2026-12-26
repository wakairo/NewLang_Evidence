fn work(d: HeapArray<u8>, x: u8) -> usize {
    let e = d;
    release_heap(e);
    release_heap(d);
    usize(x)
}
fn main() -> unit { unit }
