fn seek(d: HeapArray<u8>, want: u8) -> HeapArray<u8> {
    loop (i = usize(0)) {
        let state = loan_read(d) { |r|
            let s = array_span(r);
            if (i < len(s)) { if (read(element(s, i)) == want) { u8(1) } else { u8(0) } } else { u8(2) }
        };
        if (state == u8(1)) {
            loan_write(d) { |w|
                let s = array_span(w);
                if (i < len(s)) { store(element(s, i), u8(0)) } else { unit }
            };
            break d;
        } else {
            if (state == u8(2)) { break d; } else {
                if (i < usize(500)) { continue(i + usize(1)); } else { break d; }
            }
        }
    }
}
fn run(want: u8) -> u8 {
    match try_heap_array<u8>(usize(3)) {
        None => { u8(9) },
        Some(d) => {
            loan_write(d) { |w|
                let s = array_span(w);
                store(element(s, usize(0)), u8(4));
                store(element(s, usize(1)), u8(5));
                store(element(s, usize(2)), u8(5))
            };
            let e = seek(d, want);
            let v = loan_read(e) { |r|
                let s = array_span(r);
                if (len(s) == usize(3)) { read(element(s, usize(1))) } else { u8(8) }
            };
            release_heap(e);
            v
        },
    }
}
fn main() -> unit {
    let a = run(u8(5));
    assert(a == u8(0));
    let b = run(u8(4));
    assert(b == u8(5));
    let c = run(u8(77));
    assert(c == u8(5));
}
