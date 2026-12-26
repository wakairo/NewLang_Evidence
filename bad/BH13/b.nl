sum Made { Short(usize), Got(HeapArray<u8>), }
fn make(n: usize) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Short(n) },
        Some(b) => { Made::Got(b) },
    }
}
fn bad(n: usize) -> bool {
    match make(n) {
        Short(b) => {
            release_heap(b);
            false
        },
        Got(b) => {
            release_heap(b);
            true
        },
    }
}
fn main() -> unit {
    let r = bad(usize(3));
}
