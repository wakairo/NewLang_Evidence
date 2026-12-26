fn sum8(s: span<read,u8>) -> u32 {
    loop (i = usize(0), acc = u32(0)) {
        if (i < len(s)) {
            let x = u32(read(element(s, i)));
            if (acc < u32(4000000000)) { continue(i + usize(1), acc + x); } else { return acc; }
        } else { return acc; }
    }
}
fn fill(s: span<write,u8>, k: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), k); continue(i + usize(1)); } else { return unit; }
    }
}
fn both(s: span<write,u8>, k: u8) -> u32 {
    fill(s, k);
    sum8(s)
}
fn mid(s: span<write,u8>, k: u8) -> u32 { both(s, k) }
export(c) fn go(n: usize, k: u8) -> u32 {
    let o = try_heap_array<u8>(n);
    let d = match o {
        None => { return u32(4294967295); },
        Some(x) => { x },
    };
    let t = loan_write(d) { |w| mid(array_span(w), k) };
    release_heap(d);
    return t;
}
