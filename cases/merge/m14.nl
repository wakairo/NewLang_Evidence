fn work(d: HeapArray<u32>, mode: u8) -> Option<HeapArray<u32>> {
    let ready = if (mode == u8(0)) {
        release_heap(d);
        return Option<HeapArray<u32>>::None;
    } else {
        if (mode == u8(1)) { return Option<HeapArray<u32>>::Some(d); } else {
            loan_write(d) { |w|
                let s = array_span(w);
                if (len(s) >= usize(2)) { store(element(s, usize(1)), u32(70000)) } else { unit }
            };
            d
        }
    };
    Option<HeapArray<u32>>::Some(ready)
}
fn run(mode: u8) -> u32 {
    let d = match try_heap_array<u32>(usize(2)) { Some(v) => { v }, None => { return u32(1); } };
    match work(d, mode) {
        None => { u32(2) },
        Some(e) => {
            let v = loan_read(e) { |r|
                let s = array_span(r);
                if (len(s) >= usize(2)) { read(element(s, usize(1))) } else { u32(3) }
            };
            release_heap(e);
            v
        },
    }
}
fn main() -> unit {
    let a = run(u8(0));
    assert(a == u32(2));
    let b = run(u8(1));
    assert(b == u32(0));
    let c = run(u8(2));
    assert(c == u32(70000));
}
