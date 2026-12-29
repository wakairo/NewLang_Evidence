fn turn(t: ref<write,Array<usize,3>>, x: usize) -> usize {
    let was = read(t);
    let old = loan_read(was) { |q| read(element(array_span(q), usize(0))) };
    store(t, Array<usize,3>{x, old, usize(1)});
    old
}
export(c) fn go(nonnull s: span<write,u32>, n: usize) -> usize {
    let start = Array<usize,3>{usize(0), usize(1), usize(2)};
    let cap = if (n < len(s)) { n } else { len(s) };
    loan_write(start) { |t|
        let a = turn(t, cap);
        let b = turn(t, usize(2));
        if (b < len(s)) { store(element(s, b), u32(7)); } else { unit };
        if (a < usize(100) && b < usize(100)) { a + b } else { b }
    }
}
