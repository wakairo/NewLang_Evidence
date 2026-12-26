unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
sum Held { Zero, Bytes(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    let h = Held::Bytes(d);
    match h {
        Zero => { u8(0) },
        Bytes(b) => {
            let q = loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) {
                    store(element(s, usize(0)), u8(4));
                    x_fill(s, u8(0));
                    u8(100) / read(element(s, usize(0)))
                } else { u8(1) }
            };
            release_heap(b);
            q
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
