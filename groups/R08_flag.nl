struct Stop { hit: bool, at: usize }
sum Outcome { Done(usize), Refused(HeapArray<u8>), }
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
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
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn work(d: HeapArray<u8>, x: u8) -> Outcome {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let Stop { hit, at } = loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { break Stop { hit: true, at: i }; } else { continue(i + usize(1)); }
        } else { break Stop { hit: false, at: i }; }
    };
    if (hit) {
        release_heap(d);
        Outcome::Done(at)
    } else { Outcome::Refused(d) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            match work(d, x) {
                Done(i) => { i },
                Refused(back) => { add_cap(usize(10000), finish(back)) },
            }
        },
    }
}
