fn search(d: HeapArray<u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        let state = loan_read(d) { |r|
            let s = array_span(r);
            if (i < len(s)) { if (read(element(s, i)) == x) { u8(1) } else { u8(0) } } else { u8(2) }
        };
        if (state == u8(1)) { return i; } else {
            if (state == u8(2)) { release_heap(d); return usize(1000); } else {
                if (i < usize(100)) { continue(i + usize(1)); } else { release_heap(d); return usize(1001); }
            }
        }
    }
}
fn main() -> unit { unit }
