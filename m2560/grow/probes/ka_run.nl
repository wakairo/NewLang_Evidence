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
fn done(v: Vec) -> usize { let Vec { data, used } = v; release_heap(data); used }
fn main() -> unit {
    match try_heap_array<u8>(usize(0)) {
        None => { unit },
        Some(d) => {
            match push(Vec { data: d, used: usize(0) }, u8(5)) {
                Full(a) => { let k = done(a); unit },
                Ok(b) => {
                    match push(b, u8(6)) {
                        Full(c) => { let k = done(c); unit },
                        Ok(c) => { let k = done(c); assert(k == usize(2)); unit },
                    }
                },
            }
        },
    }
}
