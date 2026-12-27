// The most frequent byte, and how many times it is there.
fn count(t: span<write,u32>, s: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i == len(s)) { return unit; } else { unit };
        let c = usize(read(element(s, i)));
        if (c < len(t)) { let n = read(element(t, c)); if (n < u32(4294967295)) { store(element(t, c), n + u32(1)); } else { unit }; } else { unit };
        continue(i + usize(1));
    }
}
fn best(t: span<read,u32>) -> usize {
    if (len(t) == usize(0)) { return usize(0); } else { unit };
    loop (c = usize(1), b = usize(0)) {
        if (c == len(t)) { break b; } else { unit };
        if (read(element(t, c)) > read(element(t, b))) { continue(c + usize(1), c); } else { continue(c + usize(1), b); }
    }
}
export(c) fn mode(nonnull s: span<read,u8>) -> i64 {
    match try_heap_array<u32>(usize(256)) {
        None => { i64(-1) },
        Some(h) => {
            let b = loan_write(h) { |w| let t = array_span(w); count(t, s); best(t) };
            release_heap(h);
            if (b < usize(256)) { i64(u8(b)) } else { i64(-1) }
        },
    }
}
fn main() -> unit { unit }
