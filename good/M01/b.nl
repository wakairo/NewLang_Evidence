unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
sum Held { Nothing, Bytes(HeapArray<u8>), }
fn open_it(n: usize) -> Held {
    match try_heap_array<u8>(n) {
        None => { Held::Nothing },
        Some(b) => { Held::Bytes(b) },
    }
}
fn stage(h: Held, k: u8) -> Held {
    let b = match h {
        Nothing => { return Held::Nothing; },
        Bytes(x) => { x },
    };
    let code = loan_write(b) { |w| x_fill(array_span(w), k) };
    return Held::Bytes(b);
}
export(c) fn go(n: usize, k: u8) -> u32 {
    let h = open_it(n);
    let g = stage(h, k);
    match g {
        Nothing => { u32(7777) },
        Bytes(d) => { finish(d) },
    }
}
