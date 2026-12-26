struct Unsent { data: HeapArray<u8>, code: usize }
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let u = Unsent { data: d, code: usize(x) };
    let Unsent { data, code } = u;
    release_heap(data);
    let again = u@code;
    again
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
