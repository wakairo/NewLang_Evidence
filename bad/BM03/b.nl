unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
sum Held { Zero, Bytes(HeapArray<u8>), }
fn drop_it(h: Held) -> unit {
    match h {
        Zero => { },
        Bytes(b) => { release_heap(b); },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    drop_it(Held::Bytes(d));
    loan_write(d) { |w| x_fill(array_span(w), u8(1)) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
