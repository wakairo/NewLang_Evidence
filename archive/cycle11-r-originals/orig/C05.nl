fn make(n: usize) -> Option<HeapArray<u8>> {
    try_heap_array<u8>(n)
}

fn fill(s: span<write,u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), x);
            continue(i + usize(1));
        } else { break i; }
    }
}

fn count(s: Option<span<read,u8>>, x: u8) -> usize {
    match s {
        None => { usize(500) },
        Some(p) => {
            loop (i = usize(0), n = usize(0)) {
                if (i < len(p)) {
                    if (read(element(p, i)) == x) {
                        if (n < usize(400)) { continue(i + usize(1), n + usize(1)); } else { break n; }
                    } else { continue(i + usize(1), n); }
                } else { break n; }
            }
        },
    }
}

fn finish(b: HeapArray<u8>) -> usize {
    let n = loan_write(b) { |w|
        let s = array_span(w);
        if (usize(1) < len(s)) { store(element(s, usize(1)), u8(0)); } else { };
        count(Option<span<read,u8>>::Some(s), u8(7))
    };
    release_heap(b);
    n
}

fn run(n: usize) -> usize {
    match make(n) {
        None => { usize(600) },
        Some(b) => {
            let wrote = loan_write(b) { |w| fill(array_span(w), u8(7)) };
            if (wrote == n) { finish(b) } else { release_heap(b); usize(700) }
        },
    }
}

fn main() -> unit {
    let zero = run(usize(0));
    let one = run(usize(1));
    let many = run(usize(6));
    assert(zero == usize(0));
    if (one != usize(600)) { assert(one == usize(1)); } else { };
    if (many != usize(600)) { assert(many == usize(5)); } else { };
    unit
}
