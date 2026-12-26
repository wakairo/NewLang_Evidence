extern(c, struct sink) type Sink;
unchecked extern(c) fn sink_write(s: ref<write,Sink>, bytes: span<read,u8>) -> usize;

fn run_at(s: span<read,u8>, at: usize) -> u8 {
    if (at < len(s)) {
        let c = read(element(s, at));
        loop (i = at, n = u8(0)) {
            if (i < len(s) && n < u8(255)) {
                if (read(element(s, i)) == c) { continue(i + usize(1), n + u8(1)); } else { return n; }
            } else { return n; }
        }
    } else { u8(0) }
}

fn runs(s: span<read,u8>) -> usize {
    loop (i = usize(0), k = usize(0)) {
        if (i < len(s) && k < len(s)) {
            let n = usize(run_at(s, i));
            let room = len(s) - i;
            if (n > room) { return usize(0); } else { };
            if (n == usize(0)) { return usize(0); } else { };
            continue(i + n, k + usize(1));
        } else { return k; }
    }
}

fn encode(s: span<read,u8>, out: span<write,u8>) -> bool {
    loop (i = usize(0), k = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let n = run_at(s, i);
            let step = usize(n);
            if (k > len(out)) { return false; } else { };
            let left = len(out) - k;
            if (left < usize(2)) { return false; } else { };
            store(element(out, k), n);
            store(element(out, k + usize(1)), c);
            let room = len(s) - i;
            if (step > room) { return false; } else { };
            if (step == usize(0)) { return false; } else { };
            continue(i + step, k + usize(2));
        } else { return true; }
    }
}

fn pack(s: span<read,u8>) -> Option<HeapArray<u8>> {
    let k = runs(s);
    if (k > usize(1000)) { return Option<HeapArray<u8>>::None; } else { };
    match try_heap_array<u8>(k * usize(2)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            let ok = loan_write(d) { |w| encode(s, array_span(w)) };
            if (ok) { return Option<HeapArray<u8>>::Some(d); } else { };
            release_heap(d);
            Option<HeapArray<u8>>::None
        },
    }
}

export(c) fn rle_write(nonnull to: ref<write,Sink>, nonnull s: span<read,u8>) -> i32 {
    match pack(s) {
        None => { i32(-1) },
        Some(d) => {
            let sent = loan_read(d) { |r|
                let b = array_span(r);
                sink_write(to, b) == len(b)
            };
            release_heap(d);
            if (sent) { i32(0) } else { i32(-2) }
        },
    }
}
