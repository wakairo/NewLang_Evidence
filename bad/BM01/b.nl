unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
sum Filled { Full(HeapArray<u8>), Bad(i32), }
fn load(d: HeapArray<u8>, k: u8) -> Filled {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code == i32(0)) { Filled::Full(d) } else { Filled::Bad(code) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match load(d, u8(1)) {
        Bad(c) => { false },
        Full(h) => {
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
