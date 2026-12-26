fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn flip(s: span<write,u8>) -> unit {
    loop (i = usize(0), j = len(s)) {
        if (j > usize(0)) {
            let k = j - usize(1);
            if (i < k && k < len(s)) {
                swap(element(s, i), element(s, k));
                continue(i + usize(1), k);
            } else { return unit; }
        } else { return unit; }
    }
}
fn slide(s: span<write,u8>) -> unit {
    let n = len(s);
    if (n > usize(1)) {
        copy_elements(subspan(s, usize(1), n - usize(1)), subspan(s, usize(0), n - usize(1)))
    } else { unit }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            loan_write(d) { |w|
                let all = array_span(w);
                flip(all);
                slide(all)
            };
            let a = loan_read(d) { |r| get(array_span(r), usize(0)) };
            let b = loan_read(d) { |r| get(array_span(r), usize(1)) };
            let c = loan_read(d) { |r| get(array_span(r), usize(x)) };
            release_heap(d);
            let p = usize(a) * usize(1000000);
            let q = usize(b) * usize(1000);
            let pq = p + q;
            pq + usize(c)
        },
    }
}
