struct Span2 { lo: usize, hi: usize }
struct Box2 { inner: Span2, flips: usize }
fn order(a: ref<write,usize>, b: ref<write,usize>) -> bool {
    if (read(a) > read(b)) {
        swap(a, b);
        true
    } else { false }
}
fn normalize(p: Span2) -> Box2 {
    let Span2 { lo: first, hi: second } = p;
    let q = Span2 { hi: second, lo: first };
    let flipped = loan_write(q) { |w| order(w@lo, w@hi) };
    if (flipped) { Box2 { inner: q, flips: usize(1) } } else { Box2 { inner: q, flips: usize(0) } }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let b = normalize(Span2 { lo: len(s), hi: usize(x) });
    let Box2 { inner, flips } = b;
    let width = if (inner@hi >= inner@lo) { inner@hi - inner@lo } else { usize(5555) };
    let old = loan_write(b@flips) { |w| replace(w, usize(9)) };
    let mark = if (old == flips) { usize(1000) } else { usize(0) };
    add_cap(add_cap(width, mark), b@flips)
}
