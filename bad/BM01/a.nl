unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
fn load(d: HeapArray<u8>, k: u8) -> Option<HeapArray<u8>> {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code != i32(0)) { return Option<HeapArray<u8>>::None; } else { };
    Option<HeapArray<u8>>::Some(d)
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match load(d, u8(1)) {
        None => { false },
        Some(h) => {
            release_heap(h);
            true
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
