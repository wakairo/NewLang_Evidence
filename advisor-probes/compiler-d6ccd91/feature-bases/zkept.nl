struct In { x: usize, y: usize }
struct P { a: usize, b: usize, in: In }
fn set_a(r: ref<write,P>, v: usize) -> unit { store(r@a, v) }
fn set_b(r: ref<write,P>, v: usize) -> unit { store(r@b, v) }
export(c) fn kept_go(nonnull i: span<read,u8>, k: usize, m: usize) -> i64 {
    let t = Array<P,2>{P { a: usize(1), b: k, in: In { x: m, y: usize(1) } }, P { a: usize(2), b: m, in: In { x: k, y: usize(2) } }};
    let v = loan_write(t) { |w| let s = array_span(w);
        if (k < len(s) && m < len(s)) {
            let q = element(s, k); let p = element(s, m);
            let old = read(q@b);
            if (old != usize(0)) {
                set_a(p, len(i));
                store(p@a, m);
                let now = read(q@b);
                let z = usize(20) / now;
                let g = q@in; let x = read(g@x);
                if (x != usize(0)) { set_b(p, k); let y = usize(9) / x; if (y < len(i)) { read(element(i, y)) } else { u8(z % usize(200)) } } else { u8(1) }
            } else { u8(2) }
        } else { u8(3) }
    };
    i64(v)
}
