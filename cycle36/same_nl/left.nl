struct Text { data: HeapArray<u8>, left: usize }
fn size(t: ref<read,Text>) -> usize { { let n = len(array_span(t@data)); let l = read(t@left); if (l <= n) { n - l } else { usize(0) } } }
fn push(t: ref<write,Text>, x: u8) -> bool { let out = array_span(t@data); let l = read(t@left); if (l >= usize(1) && l <= len(out)) { store(element(out, len(out) - l), x); store(t@left, l - usize(1)); true } else { false } }
fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
            let fits = loan_write(big) { |w|
                let to = array_span(w); let from = array_span(t@data);
                if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from); true } else { false }
            };
            if (fits && n >= len(array_span(t@data))) { let l = read(t@left); let more = n - len(array_span(t@data)); if (l <= usize(1000)) { if (more <= usize(1000)) { store(t@left, l + more) } else { unit } } else { unit }; release_heap(replace(t@data, big)); true } else { release_heap(big); false }
        },
    }
}
fn start(d: HeapArray<u8>) -> Text { let n = loan_read(d) { |r| len(array_span(r)) }; Text { data: d, left: n } }
export(c) fn go(n: usize) -> usize { match try_heap_array<u8>(usize(4)) { None => { usize(99) }, Some(d) => { let t = start(d);
 let a = loan_write(t) { |w| push(w, u8(7)) }; let s0 = loan_read(t) { |r| size(r) }; let b = loan_write(t) { |w| grow(w, n) }; let s = loan_read(t) { |r| size(r) };  let Text { data, left } = t; release_heap(data); if (b) { s + usize(10) } else { s } }, } }
