fn t(nonce: ref<write,usize>, d: usize) -> usize {
    let x = read(nonce); assert(x < usize(10000000)); assert(d < usize(10));
    store(nonce, x * usize(10) + d);
    d
}
export(c) fn f(nonnull w: ref<write,usize>) -> bool {
    let a = t(w, usize(1)); let r = t(w, usize(2)) == t(w, usize(3));
    t(w, usize(4)) == t(w, usize(5)) || (r || t(w, usize(6)) == t(w, usize(7)))
}
