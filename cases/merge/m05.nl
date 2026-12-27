fn put(d: HeapArray<u8>, at: usize, x: u8) -> HeapArray<u8> {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let roomy = if (at < n) { d } else {
        if (at < usize(1000)) {
            match try_heap_array<u8>(at + usize(1)) {
                None => { d },
                Some(big) => {
                    loan_read(d) { |old| loan_write(big) { |new|
                        let from = array_span(old);
                        let to = array_span(new);
                        if (len(from) <= len(to)) {
                            copy_elements(subspan(to, usize(0), len(from)), from)
                        } else { unit }
                    } };
                    release_heap(d);
                    big
                },
            }
        } else { d }
    };
    loan_write(roomy) { |w|
        let s = array_span(w);
        if (at < len(s)) { store(element(s, at), x) } else { unit }
    };
    roomy
}
fn weigh(s: span<read,u8>) -> u32 {
    loop (i = usize(0), t = u32(0)) {
        if (i < len(s)) {
            if (t < u32(100000)) { continue(i + usize(1), t + u32(read(element(s, i)))); } else { break t; }
        } else { break t; }
    }
}
fn run() -> u32 {
    let a = match try_heap_array<u8>(usize(2)) { Some(v) => { v }, None => { return u32(0); } };
    let b = put(a, usize(1), u8(10));
    let c = put(b, usize(5), u8(200));
    let d = put(c, usize(0), u8(3));
    let e = put(d, usize(5000), u8(100));
    let t = loan_read(e) { |r| weigh(array_span(r)) };
    release_heap(e);
    t
}
fn main() -> unit {
    let t = run();
    assert(t == u32(213));
}
