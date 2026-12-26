fn cross(flags: span<write,bool>, p: usize) -> unit {
    loop (k = p) {
        if (k < len(flags)) {
            if (p <= usize(1000)) {
                if (k <= usize(1000)) {
                    let next = k + p;
                    if (next < len(flags)) { store(element(flags, next), true) } else { unit };
                    if (p == usize(0)) { return unit; } else { continue(next); }
                } else { return unit; }
            } else { return unit; }
        } else { return unit; }
    }
}
fn count(flags: span<write,bool>) -> usize {
    loop (i = usize(2), primes = usize(0)) {
        if (i < len(flags)) {
            if (read(element(flags, i))) { continue(i + usize(1), primes); } else {
                cross(flags, i);
                if (primes < i) { continue(i + usize(1), primes + usize(1)); } else { return primes; }
            }
        } else { return primes; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<bool>(usize(x)) {
        None => { usize(4242) },
        Some(d) => {
            let n = loan_write(d) { |w| count(array_span(w)) };
            release_heap(d);
            n
        },
    }
}
