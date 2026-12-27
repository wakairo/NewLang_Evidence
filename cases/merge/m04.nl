fn pick(a: HeapArray<u8>, b: HeapArray<u8>, want: Option<u8>) -> HeapArray<u8> {
    match want {
        None => {
            release_heap(b);
            a
        },
        Some(v) => {
            release_heap(a);
            loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) { store(element(s, usize(0)), v) } else { unit }
            };
            b
        },
    }
}
fn head_and_end(d: HeapArray<u8>) -> u8 {
    let v = loan_read(d) { |r|
        let s = array_span(r);
        if (len(s) == usize(0)) { u8(200) } else { read(element(s, usize(0))) }
    };
    release_heap(d);
    v
}
fn run(want: Option<u8>) -> u8 {
    match try_heap_array<u8>(usize(1)) {
        None => { u8(201) },
        Some(a) => {
            match try_heap_array<u8>(usize(2)) {
                None => { release_heap(a); u8(202) },
                Some(b) => { head_and_end(pick(a, b, want)) },
            }
        },
    }
}
fn main() -> unit {
    let x = run(Option<u8>::None);
    assert(x == u8(0));
    let y = run(Option<u8>::Some(u8(31)));
    assert(y == u8(31));
}
