struct Text { data: HeapArray<u8>, used: usize }
fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
            let fits = loan_write(big) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (fits) {
                release_heap(replace(t@data, big));
                true
            } else {
                release_heap(big);
                false
            }
        },
    }
}
fn push(t: ref<write,Text>, x: u8) -> bool {
    let at = read(t@used);
    let room = if (at < len(array_span(t@data))) { true } else { if (at > usize(1000000)) { false } else { grow(t, { at * usize(2) } + usize(8)) } };
    if (room) {
        let out = array_span(t@data);
        if (at < len(out)) { store(element(out, at), x); store(t@used, at + usize(1)); true } else { false }
    } else { false }
}
fn end_text(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(b) => {
            let t = Text { data: b, used: usize(0) };
            loan_write(t) { |w| loop (i = usize(0)) { if (i >= usize(100)) { break unit; } else { unit }; let ok = push(w, u8(i)); assert(ok); continue(i + usize(1)); } };
            loan_read(t) { |r| let s = array_span(r@data); let n = len(s); assert(n >= usize(100)); let v = read(element(s, usize(77))); assert(v == u8(77)); };
            end_text(t)
        },
    }
}
