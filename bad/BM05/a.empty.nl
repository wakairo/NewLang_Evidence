unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    match Option<HeapArray<u8>>::Some(d) {
        None => { u8(0) },
        Some(b) => {
            let v = loan_write(b) { |w|
                let s = array_span(w);
                let n = x_read(s);
                if (n > usize(0)) { read(element(s, n - usize(1))) } else { u8(0) }
            };
            release_heap(b);
            v
        },
    }
}
fn main() -> unit { unit }
