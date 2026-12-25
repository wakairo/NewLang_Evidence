fn copy_common(dst: span<write,u8>, src: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(src)) {
            if (i < len(dst)) {
                store(element(dst, i), read(element(src, i)));
                continue(i + usize(1));
            } else { break i; }
        } else { break i; }
    }
}

fn number(s: span<write,u8>) -> unit {
    loop (i = usize(0), k = u8(10)) {
        if (i < len(s)) {
            store(element(s, i), k);
            if (k < u8(200)) { continue(i + usize(1), k + u8(1)); } else { break unit; }
        } else { break unit; }
    }
}

fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}

fn move_over(n: usize, m: usize, want: usize, tail: u8) -> unit {
    match try_heap_array<u8>(n) {
        None => { unit },
        Some(from) => {
            match try_heap_array<u8>(m) {
                None => { release_heap(from) },
                Some(to) => {
                    loan_write(from) { |f| number(array_span(f)) };
                    let c = loan_read(from) { |f|
                        loan_write(to) { |t| copy_common(array_span(t), array_span(f)) }
                    };
                    release_heap(from);
                    let z = loan_read(to) { |t| at(array_span(t), usize(2)) };
                    release_heap(to);
                    assert(c == want);
                    assert(z == tail);
                    unit
                },
            }
        },
    }
}

fn main() -> unit {
    move_over(usize(3), usize(5), usize(3), u8(12));
    move_over(usize(2), usize(4), usize(2), u8(0));
    move_over(usize(4), usize(1), usize(1), u8(255));
    unit
}
