struct Vec { data: HeapArray<u8>, used: usize }
sum Pushed { Ok(Vec), Full(Vec), }
fn put_at(d: span<write,u8>, i: usize, x: u8) -> unit { if (i < len(d)) { store(element(d, i), x) } else { unit } }
fn copy_front(to: span<write,u8>, from: span<read,u8>) -> unit {
    if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from) } else { unit }
}
fn twice(n: usize) -> usize {
    if (n == usize(0)) { usize(4) } else { if (n <= usize(1000000000)) { n * usize(2) } else { n } }
}
fn push(v: Vec, x: u8) -> Pushed {
    let Vec { data, used } = v;
    let cap = loan_read(data) { |r| len(array_span(r)) };
    if (used < cap) {
        loan_write(data) { |w| put_at(array_span(w), used, x) };
        Pushed::Ok(Vec { data: data, used: used + usize(1) })
    } else {
        let more = twice(cap);
        if (used < more) {
            match try_heap_array<u8>(more) {
                None => { Pushed::Full(Vec { data: data, used: used }) },
                Some(big) => {
                    loan_write(big) { |w| loan_read(data) { |r| copy_front(array_span(w), array_span(r)) } };
                    release_heap(data);
                    loan_write(big) { |w| put_at(array_span(w), used, x) };
                    Pushed::Ok(Vec { data: big, used: used + usize(1) })
                },
            }
        } else { Pushed::Full(Vec { data: data, used: used }) }
    }
}
fn collect(s: span<read,u8>, start: Vec) -> Pushed {
    loop (i = usize(0), v = start) {
        if (i < len(s)) {
            match push(v, read(element(s, i))) {
                Full(a) => { break Pushed::Full(a); },
                Ok(b) => { continue(i + usize(1), b); },
            }
        } else { break Pushed::Ok(v); }
    }
}
fn main() -> unit { unit }
