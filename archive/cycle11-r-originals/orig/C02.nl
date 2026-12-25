fn size_and_first(n: usize) -> usize {
    match try_heap_array<u32>(n) {
        None => { usize(900) },
        Some(b) => {
            let got = loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) {
                    let old = replace(element(s, usize(0)), u32(41));
                    let now = read(element(s, usize(0)));
                    if (old == u32(0)) {
                        if (now == u32(41)) { len(s) } else { usize(700) }
                    } else { usize(800) }
                } else { len(s) }
            };
            release_heap(b);
            got
        },
    }
}

fn main() -> unit {
    let zero = size_and_first(usize(0));
    let one = size_and_first(usize(1));
    assert(zero == usize(0));
    if (one != usize(900)) { assert(one == usize(1)); } else { };
    unit
}
