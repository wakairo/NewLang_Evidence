unchecked extern(c) fn x_div(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool;
fn put(out: ref<write,Array<i32,2>>, q: i32, r: i32) -> unit {
    let s = array_span(out);
    store(element(s, usize(0)), q);
    store(element(s, usize(1)), r);
}
fn mid(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool { x_div(a, b, q, r) }
export(c) fn go(a: i32, b: i32, nonnull out: ref<write,Array<i32,2>>) -> bool {
    let q = i32(-1);
    let r = i32(-2);
    let ok = loan_write(q) { |qw| loan_write(r) { |rw| mid(a, b, qw, rw) } };
    put(out, q, r);
    return ok;
}
