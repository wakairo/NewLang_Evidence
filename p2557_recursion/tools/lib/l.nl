struct P { at: usize, deep: usize }
unchecked extern(c) fn note(x: u32) -> u32;
fn walk(s: span<read,u8>, p: ref<write,P>, out: span<write,u8>) -> u32 {
    let i = read(p@at);
    if (i < len(s)) {
        store(p@at, i + usize(1));
        if (i < len(out)) { store(element(out, i), read(element(s, i))); } else { unit };
        note(u32(i % usize(7)));
        walk(s, p, out)
    } else { u32(5) }
}
export(c) fn run(nonnull s: span<read,u8>, nonnull out: span<write,u8>) -> u32 {
    let p = P { at: usize(0), deep: usize(0) };
    loan_write(p) { |q| walk(s, q, out) }
}
export(c) fn again(n: u32) -> u32 {
    if (n == u32(0)) { return u32(1); } else { unit };
    let r = again(n - u32(1));
    let k = note(r);
    k
}
