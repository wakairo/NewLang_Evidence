fn count(n: usize) -> Array<u32,2> {
    loop (i = usize(0), a = Array<u32,2>{u32(0), u32(0)}) {
        if (i >= n) { break a; } else { unit };
        let v = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
        assert(v == u32(0));
        let k = v + u32(1);
        continue(i + usize(1), Array<u32,2>{k, k});
    }
}
fn use(n: usize) -> u32 {
    let a = count(n);
    let v = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
    v + u32(1)
}
