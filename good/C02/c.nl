unchecked extern(c) fn x_div(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool;
fn put(out: ref<write,Array<i32,2>>, q: i32, r: i32) -> unit {
    let s = array_span(out);
    store(element(s, usize(0)), q);
    store(element(s, usize(1)), r);
}
struct Qr { q: i32, r: i32 }
export(c) fn go(a: i32, b: i32, nonnull out: ref<write,Array<i32,2>>) -> bool {
    let p = Qr { q: i32(-1), r: i32(-2) };
    let ok = loan_write(p@q) { |qw| loan_write(p@r) { |rw| x_div(a, b, qw, rw) } };
    let Qr { q, r } = p;
    put(out, q, r);
    ok
}
