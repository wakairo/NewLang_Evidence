fn insert(s: span<write,u32>, used: usize, x: u32) -> unit {
    loop (hole = used) {
        if (hole > usize(0)) {
            let k = hole - usize(1);
            if (hole < len(s)) {
                if (k < len(s)) {
                    let v = read(element(s, k));
                    if (v > x) {
                        store(element(s, hole), v);
                        continue(k);
                    } else {
                        store(element(s, hole), x);
                        break unit;
                    }
                } else { break unit; }
            } else { break unit; }
        } else {
            if (usize(0) < len(s)) { store(element(s, usize(0)), x); } else { };
            break unit;
        }
    }
}

fn gather(tmp: span<write,u32>, s: span<read,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            insert(tmp, i, read(element(s, i)));
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn copy_common(dst: span<write,u32>, src: span<read,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(src)) {
            if (i < len(dst)) {
                store(element(dst, i), read(element(src, i)));
                continue(i + usize(1));
            } else { break unit; }
        } else { break unit; }
    }
}

fn sort(s: span<write,u32>) -> bool {
    match try_heap_array<u32>(len(s)) {
        None => { false },
        Some(tmp) => {
            loan_write(tmp) { |w| gather(array_span(w), s) };
            loan_read(tmp) { |r| copy_common(s, array_span(r)) };
            release_heap(tmp);
            true
        },
    }
}

fn at(s: span<read,u32>, i: usize) -> u32 {
    if (i < len(s)) { read(element(s, i)) } else { u32(4000000000) }
}

fn main() -> unit {
    let none = Array<u32,0>{};
    let many = Array<u32,4>{u32(40), u32(10), u32(30), u32(10)};
    let z = loan_write(none) { |w| sort(array_span(w)) };
    let ok = loan_write(many) { |w| sort(array_span(w)) };
    let a = loan_read(many) { |r| at(array_span(r), usize(0)) };
    let b = loan_read(many) { |r| at(array_span(r), usize(1)) };
    let c = loan_read(many) { |r| at(array_span(r), usize(2)) };
    let d = loan_read(many) { |r| at(array_span(r), usize(3)) };
    assert(z);
    if (ok) {
        assert(a == u32(10));
        assert(b == u32(10));
        assert(c == u32(30));
        assert(d == u32(40));
    } else {
        assert(a == u32(40));
        assert(b == u32(10));
        assert(c == u32(30));
        assert(d == u32(10));
    };
    unit
}
