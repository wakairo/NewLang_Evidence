struct Unsent { data: HeapArray<u8>, code: usize }
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let u = Unsent { data: d, code: usize(x) };
    let Unsent { data, code } = u;
    release_heap(data);
    let again = u@code;
    again
}
fn main() -> unit { unit }
