fn first_of(n: usize, spare: HeapArray<u16>) -> HeapArray<u16> {
    let got = if (n > usize(50)) { Option<HeapArray<u16>>::None } else { try_heap_array<u16>(n) };
    match got {
        None => {
            loan_write(spare) { |w|
                let s = array_span(w);
                if (len(s) > usize(0)) { store(element(s, usize(0)), u16(1234)) } else { unit }
            };
            spare
        },
        Some(fresh) => { release_heap(spare); fresh },
    }
}
fn run(n: usize) -> u16 {
    match try_heap_array<u16>(usize(1)) {
        None => { u16(1) },
        Some(spare) => {
            let d = first_of(n, spare);
            let v = loan_read(d) { |r|
                let s = array_span(r);
                if (len(s) > usize(0)) { read(element(s, usize(0))) } else { u16(5) }
            };
            release_heap(d);
            v
        },
    }
}
fn main() -> unit {
    let a = run(usize(51));
    assert(a == u16(1234));
    let b = run(usize(50));
    assert(b == u16(0));
    let c = run(usize(0));
    assert(c == u16(5));
}
