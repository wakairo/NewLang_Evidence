struct Vec { data: HeapArray<u32>, used: usize }
fn grown(v: Vec) -> Option<Vec> {
    let Vec { data, used } = v;
    let n = loan_read(data) { |r| len(array_span(r)) };
    if (n > usize(1000000) || used > n) { release_heap(data); return Option<Vec>::None; } else { unit };
    let more = if (n == usize(0)) { usize(4) } else { n * usize(2) };
    match try_heap_array<u32>(more) {
        None => { release_heap(data); Option<Vec>::None },
        Some(big) => {
            loan_read(data) { |r| loan_write(big) { |w|
                let from = array_span(r);
                let to = array_span(w);
                copy_elements(subspan(to, usize(0), len(from)), from)
            } };
            release_heap(data);
            Option<Vec>::Some(Vec { data: big, used: used })
        },
    }
}
fn push(v: Vec, x: u32) -> Option<Vec> {
    let full = loan_read(v) { |r| let s = array_span(r@data); read(r@used) >= len(s) };
    let ready = if (full) { match grown(v) { None => { return Option<Vec>::None; }, Some(g) => { g } } } else { v };
    let ok = loan_write(ready) { |w|
        let s = array_span(w@data);
        let n = read(w@used);
        if (n < len(s)) { store(element(s, n), x); store(w@used, n + usize(1)); true } else { false }
    };
    if (ok) { Option<Vec>::Some(ready) } else {
        let Vec { data, used } = ready;
        release_heap(data);
        Option<Vec>::None
    }
}
fn fill(n: u32) -> Option<Vec> {
    let start = match try_heap_array<u32>(usize(2)) { None => { return Option<Vec>::None; }, Some(d) => { Vec { data: d, used: usize(0) } } };
    loop (i = u32(0), v = start) {
        if (i >= n) { return Option<Vec>::Some(v); } else { unit };
        match push(v, i) {
            None => { return Option<Vec>::None; },
            Some(next) => { continue(i + u32(1), next); },
        }
    }
}
fn main() -> unit {
    match fill(u32(9)) {
        None => { unit },
        Some(v) => {
            let Vec { data, used } = v;
            release_heap(data);
            assert(used == usize(9));
        },
    }
}
