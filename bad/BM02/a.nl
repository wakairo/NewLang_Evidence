unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    let o = Option<HeapArray<u8>>::Some(d);
    match o {
        None => { i32(0) },
        Some(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                release_heap(b);
                x_fill(s, u8(1))
            }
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
