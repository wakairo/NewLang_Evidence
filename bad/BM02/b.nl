unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
sum Held { Zero, Bytes(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    let o = Held::Bytes(d);
    match o {
        Zero => { i32(0) },
        Bytes(b) => {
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
