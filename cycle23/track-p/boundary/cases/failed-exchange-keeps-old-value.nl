struct Pile { data: HeapArray<u8>, used: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn outer(p: ref<write,Pile>, n: usize) -> bool { grow(p, n) }
fn size(p: ref<read,Pile>) -> usize { let s = array_span(p@data); len(s) }
fn two(p: ref<write,Pile>, q: ref<write,Pile>, n: usize) -> bool { let a = grow(p, n); let b = grow(q, n); a && b }

fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let q = Pile { data: first, used: usize(7) };
            loan_write(q) { |p|
                let span = array_span(p@data);
                let n = len(span);
                assert(usize(2) < n);
                store(element(span, usize(2)), u8(73))
            };
            let changed = loan_write(q) { |p| outer(p, usize(1)) };
            loan_read(q) { |p|
                let span = array_span(p@data);
                let n = len(span);
                let used = read(p@used);
                if (changed) {
                    assert(n == usize(1));
                    assert(used == usize(0));
                    let v = read(element(span, usize(0)));
                    assert(v == u8(0));
                } else {
                    assert(n == usize(8));
                    assert(used == usize(7));
                    let v = read(element(span, usize(2)));
                    assert(v == u8(73));
                }
            };
            let Pile { data, used } = q;
            release_heap(data)
        },
    }
}
