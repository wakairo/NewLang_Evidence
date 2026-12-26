unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    match Option<HeapArray<u8>>::Some(d) {
        None => { i32(0) },
        Some(b) => {
            release_heap(b);
            loan_write(b) { |w| x_fill(array_span(w), u8(1)) }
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
