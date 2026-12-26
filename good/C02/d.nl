unchecked extern(c) fn x_div(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool;
fn put(out: ref<write,Array<i32,2>>, q: i32, r: i32) -> unit {
    let s = array_span(out);
    store(element(s, usize(0)), q);
    store(element(s, usize(1)), r);
}
export(c) fn go(a: i32, b: i32, nonnull out: ref<write,Array<i32,2>>) -> bool {
    let t = Array<i32,2>{i32(-1), i32(-2)};
    let ok = loan_write(t) { |w|
        let s = array_span(w);
        let qw = element(s, usize(0));
        x_div(a, b, qw, element(s, usize(1)))
    };
    let q = loan_read(t) { |r| read(element(array_span(r), usize(0))) };
    let r = loan_read(t) { |v| read(element(array_span(v), usize(1))) };
    put(out, q, r);
    ok
}
