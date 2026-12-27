struct Text { data: HeapArray<u8>, used: usize }

fn new_text(data: HeapArray<u8>) -> Text {
    Text { data: data, used: usize(0) }
}

fn push(t: ref<write,Text>, x: u8) -> bool {
    let out = array_span(t@data);
    let at = read(t@used);
    if (at < len(out)) {
        store(element(out, at), x);
        store(t@used, at + usize(1));
        true
    } else { false }
}

fn end_text(t: Text) -> unit {
    let Text { data, used } = t;
    release_heap(data)
}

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
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let t = new_text(b);
            let ok = loan_write(t) { |w| push(w, u8(65)) };
            let g = loan_write(t) { |w| grow(w, usize(8)) };
            assert(g);
            end_text(t)
        },
    }
}
