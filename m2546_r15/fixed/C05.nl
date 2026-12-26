fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn sum4(a: Array<u8,4>, seen: ref<write,usize>) -> unit {
    loan_read(a) { |r| let t = array_span(r);
        one(seen, read(element(t, usize(0)))); one(seen, read(element(t, usize(1)))); one(seen, read(element(t, usize(2)))); one(seen, read(element(t, usize(3)))) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let a = Array<u8,4>{x, u8(2), u8(3), x};
    let n = usize(0);
    loan_write(n) { |w| sum4(a, w) };
    loan_write(a) { |w| store(element(array_span(w), usize(1)), u8(200)) };
    loan_write(n) { |w| sum4(a, w) };
    add_cap(n, len(s))
}
fn one(seen: ref<write,usize>, v: u8) -> unit { let old = read(seen); if (old <= usize(100000)) { store(seen, old + usize(v)) } else { unit } }
