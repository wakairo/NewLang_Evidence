fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
struct Pixel { r: u8, g: u8, tag: u32 }
fn paint(px: span<write,Pixel>, s: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(px)) {
            if (i < len(s)) {
                let v = read(element(s, i));
                store(element(px, i), Pixel { r: v, g: u8(1), tag: u32(v) + u32(1000) });
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}
fn weigh(px: span<read,Pixel>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(px)) {
            let e = element(px, i);
            let p = read(e);
            let own = usize(p@r) + usize(p@g);
            continue(i + usize(1), add_cap(acc, add_cap(own, usize(p@tag))));
        } else { return acc; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<Pixel>(usize(x)) {
        None => { usize(4242) },
        Some(d) => {
            loan_write(d) { |w| paint(array_span(w), s) };
            let t = loan_read(d) { |r| weigh(array_span(r)) };
            release_heap(d);
            t
        },
    }
}
