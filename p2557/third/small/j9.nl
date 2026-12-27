struct Tally { low: u32, high: u32 }
fn bump(a: Array<u32,4>, k: usize) -> Array<u32,4> {
    loan_write(a) { |w|
        let e = element(array_span(w), usize(0));
        let n = read(e);
        if (n < u32(100)) { store(e, n + u32(1)); } else { unit };
        let s = array_span(w);
        if (k < len(s)) { store(element(s, k), u32(7)); } else { unit }
    };
    a
}
fn count(n: usize) -> Array<u32,4> {
    loop (i = usize(0), a = Array<u32,4>{u32(0), u32(0), u32(0), u32(0)}) {
        if (i >= n) { break a; } else { unit };
        if (i == usize(9)) { return a; } else { unit };
        let b = bump(a, i);
        if (i == usize(2)) { continue(i + usize(1), b); } else { unit };
        continue(i + usize(1), b);
    }
}
fn swap2(n: u32) -> Array<u8,2> {
    loop (i = u32(0), a = Array<u8,2>{u8(1), u8(2)}, b = Array<u8,2>{u8(3), u8(4)}) {
        if (i >= n) { break a; } else { unit };
        continue(i + u32(1), b, a);
    }
}
fn cells(n: i32) -> Array<Tally,2> {
    loop (i = i32(0), t = Array<Tally,2>{Tally { low: u32(0), high: u32(0) }, Tally { low: u32(1), high: u32(1) }}) {
        if (i >= n) { break t; } else { unit };
        loan_write(t) { |w| let e = element(array_span(w), usize(1)); store(e@high, u32(5)); };
        continue(i + i32(1), t);
    }
}
fn main() -> unit {
    let a = count(usize(6));
    let x = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
    assert(x == u32(12));
    let y = loan_read(a) { |r| read(element(array_span(r), usize(3))) };
    assert(y == u32(7));
    let b = swap2(u32(3));
    let z = loan_read(b) { |r| read(element(array_span(r), usize(0))) };
    assert(z == u8(3));
    let c = cells(i32(2));
    let h = loan_read(c) { |r| let e = element(array_span(r), usize(1)); read(e@high) };
    assert(h == u32(5));
}
