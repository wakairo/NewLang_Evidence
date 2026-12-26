fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn work(d: HeapArray<u8>, x: u8) -> HeapArray<u8> {
    loan_read(d) { |r|
        let v = get(array_span(r), usize(0));
        if (v == x) { return d; } else { unit }
    };
    d
}
fn main() -> unit { unit }
