struct Book { data: HeapArray<u8>, used: usize }
sum Got { Empty, Full(HeapArray<u8>), }
fn make(n: usize) -> Got { match try_heap_array<u8>({ n % usize(16) } + usize(4)) { None => { Got::Empty }, Some(h) => { Got::Full(h) }, } }
fn fill(k: ref<write,Book>, v: u8) -> unit { if (usize(2) < len(array_span(k@data))) { store(element(array_span(k@data), usize(2)), v) } else { unit } }
fn note(k: ref<write,Book>, u: usize) -> unit { store(k@used, u) }
fn mark(k: ref<write,Book>) -> usize { let size = len(array_span(k@data)); note(k, usize(1)); size }
fn grow(k: ref<write,Book>, n: usize) -> bool { match make(n) { Empty => { false }, Full(h) => { release_heap(replace(k@data, h)); true }, } }
fn first(k: ref<read,Book>) -> u8 { let s = array_span(k@data); let u = read(k@used); if (u < len(s)) { read(element(s, u)) } else { u8(9) } }
fn done(b: HeapArray<u8>) -> u8 { let v = loan_read(b) { |r| let s = array_span(r); if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u8(0) } }; release_heap(b); v }
fn close(k: Book) -> u8 { let Book { data, used } = k; done(data) }
export(c) fn go(x: u8, n: usize) -> usize {
    match make(n) { Empty => { usize(0) }, Full(h) => {
        let k = Book { data: h, used: usize(2) };
        loan_write(k) { |w| fill(w, x) };
        let a = loan_read(k) { |r| first(r) };
        let size = loan_write(k) { |w| mark(w) };
        let ok = loan_write(k) { |w| grow(w, n) };
        let b = loan_read(k) { |r| first(r) };
        { usize(a) * usize(256) } + { usize(b) + { usize(close(k)) + size % usize(2) } }
    }, }
}
