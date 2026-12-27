struct Cell { x: i32, on: bool }
fn change(a: Array<u8,3>, k: usize, x: u8) -> Array<u8,3> {
    loan_write(a) { |w| let s = array_span(w); if (k < len(s)) { store(element(s, k), x); } else { unit } };
    a
}
fn pick(k: usize, a: Array<u8,3>, m: ref<write,u32>) -> Array<u8,3> {
    if (k == usize(0)) { store(m, u32(1)); return a; } else { unit };
    if (k == usize(1)) { store(m, u32(2)); return change(a, k, u8(9)); } else { unit };
    let b = if (k == usize(2)) { change(a, usize(2), u8(8)) } else { a };
    let o = if (k == usize(3)) { Option<u8>::Some(u8(5)) } else { Option<u8>::None };
    let c = match o { Some(v) => { change(b, usize(0), v) }, None => { b } };
    c
}
fn cells(o: Option<i32>) -> Array<Cell,2> {
    match o {
        None => { Array<Cell,2>{Cell { x: i32(0), on: false }, Cell { x: i32(1), on: false }} },
        Some(v) => { Array<Cell,2>{Cell { x: v, on: true }, Cell { x: i32(1), on: false }} },
    }
}
fn search(n: usize) -> Array<u8,2> {
    loop (i = usize(0), a = Array<u8,2>{u8(0), u8(0)}) {
        if (i >= usize(5)) { return a; } else { unit };
        if (i == n) { return Array<u8,2>{u8(1), u8(1)}; } else { unit };
        continue(i + usize(1), if (i == usize(3)) { Array<u8,2>{u8(7), u8(7)} } else { a });
    }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let m = u32(0);
    let b = loan_write(m) { |w| pick(usize(1), a, w) };
    let x = loan_read(b) { |r| read(element(array_span(r), usize(1))) };
    assert(x == u8(9));
    assert(m == u32(2));
    let c = cells(Option<i32>::Some(i32(-4)));
    let y = loan_read(c) { |r| let e = element(array_span(r), usize(0)); read(e@x) };
    assert(y == i32(-4));
    let d = search(usize(9));
    let z = loan_read(d) { |r| read(element(array_span(r), usize(1))) };
    assert(z == u8(7));
}
