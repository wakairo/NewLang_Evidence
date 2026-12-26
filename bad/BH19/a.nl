struct Buf { data: HeapArray<u8>, used: usize }
fn close_it(b: ref<write,Buf>) -> unit {
    release_heap(b@data)
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let b = Buf { data: d, used: usize(0) };
    loan_write(b) { |w| close_it(w) };
    let Buf { data, used } = b;
    release_heap(data);
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
