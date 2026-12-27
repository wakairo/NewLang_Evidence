struct Pack { data: HeapArray<u8>, tag: u8 }
sum Outcome { Same(Pack), Bigger(Pack), Lost(u8), }
fn widen(p: Pack, by: usize) -> Outcome {
    let Pack { data, tag } = p;
    if (by == usize(0)) { Outcome::Same(Pack { data: data, tag: tag }) } else {
        if (by > usize(100)) { release_heap(data); Outcome::Lost(tag) } else {
            match try_heap_array<u8>(by) {
                None => { Outcome::Same(Pack { data: data, tag: tag }) },
                Some(fresh) => { release_heap(data); Outcome::Bigger(Pack { data: fresh, tag: u8(9) }) },
            }
        }
    }
}
fn settle(o: Outcome) -> usize {
    match o {
        Same(p) => { let Pack { data, tag } = p; release_heap(data); usize(tag) },
        Bigger(p) => {
            let Pack { data, tag } = p;
            let n = loan_read(data) { |r| len(array_span(r)) };
            release_heap(data);
            if (n < usize(1000)) { n + usize(tag) } else { usize(0) }
        },
        Lost(t) => { usize(1000) },
    }
}
fn run(by: usize) -> usize {
    match try_heap_array<u8>(usize(4)) {
        None => { usize(2000) },
        Some(d) => { settle(widen(Pack { data: d, tag: u8(6) }, by)) },
    }
}
fn main() -> unit {
    let a = run(usize(0));
    assert(a == usize(6));
    let b = run(usize(20));
    assert(b == usize(29));
    let c = run(usize(101));
    assert(c == usize(1000));
}
