struct Out { pos: usize, spare: usize }
fn least(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn count(d: span<write,u8>, v: u8, n: usize) -> usize {
    let most = least(n, len(d));
    loop (i = usize(0), found = usize(0)) {
        if (i < most) {
            let x = read(element(d, i));
            continue(i + usize(1), if (x == v) { found + usize(1) } else { found });
        } else { break found; }
    }
}
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {
    let p = read(q@pos);
    let same = count(d, v, p);
    let first = least(same, len(d));
    if (p < len(d)) {
        store(element(d, p), v);
        store(q@pos, p + usize(1));
        store(q@spare, len(d) - first);
    } else { unit };
}
fn one(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { put(d, q, v); put(d, q, v); put(d, q, v) }
fn two(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { one(d, q, v); one(d, q, v); one(d, q, v) }
fn three(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { two(d, q, v); two(d, q, v); two(d, q, v) }
fn four(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { three(d, q, v); three(d, q, v); three(d, q, v) }
fn five(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { four(d, q, v); four(d, q, v); four(d, q, v) }
fn fill(d: span<write,u8>, v: u8) -> usize {
    let o = Out { pos: usize(0), spare: usize(0) };
    loan_write(o) { |q| five(d, q, v) };
    let Out { pos, spare } = o;
    assert(spare == usize(1));
    pos
}
fn main() -> unit {
    let a = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let n = loan_write(a) { |r| fill(array_span(r), u8(7)) };
    assert(n == usize(8));
    unit
}
