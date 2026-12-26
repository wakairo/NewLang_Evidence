unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Full(Buf), Zero, }
fn load(d: HeapArray<u8>) -> Got {
    let n = loan_write(d) { |w| x_read(array_span(w)) };
    Got::Full(Buf { data: d, used: n })
}
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    match load(d) {
        Zero => { u8(0) },
        Full(b) => {
            let n = b@used;
            let v = loan_read(b) { |r|
                let s = array_span(r@data);
                if (n > usize(0)) { read(element(s, n - usize(1))) } else { u8(0) }
            };
            let Buf { data, used } = b;
            release_heap(data);
            v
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
