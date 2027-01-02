unchecked extern(c) fn c_read(k: u8) -> u8;
struct Pos { at: usize, seen: u8 }
fn cap(n: usize) -> usize { if (n < usize(6)) { n } else { usize(5) } }
fn mid(n: usize) -> usize { cap(n) }
fn cell(n: usize) -> u8 {
    let t = Array<u8,8> { u8(3), u8(1), u8(4), u8(1), u8(5), u8(9), u8(2), u8(6) };
    loan_read(t) { |q| read(element(array_span(q), mid(n))) }
}
fn mark(p: ref<write,Pos>, v: u8) -> unit { store(p@seen, v) }
fn keep(n: usize, v: u8) -> u8 {
    let t = Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) };
    let p = Pos { at: n % usize(8), seen: u8(0) };
    loan_write(p) { |w| mark(w, v) };
    loan_read(t) { |q| read(element(array_span(q), p@at)) }
}
fn ask(k: usize) -> usize { assert(k < usize(8)); k }
fn over(k: usize) -> usize { ask(k) }
fn far(n: usize) -> u8 {
    let t = Array<u8,8> { u8(3), u8(1), u8(4), u8(1), u8(5), u8(9), u8(2), u8(6) };
    loan_read(t) { |q| read(element(array_span(q), over(n))) }
}
fn sensor(k: u8) -> u8 { let v = c_read(k); if (v < u8(16)) { v } else { u8(15) } }
fn scale(k: u8) -> u8 { sensor(k) * u8(16) }
fn down(n: usize) -> usize { if (n == usize(0)) { usize(0) } else { down(n - usize(1)) } }
export(c) fn go(x: u8, n: usize) -> usize { { usize(cell(n)) + usize(keep(n, x)) } + { usize(far(usize(x % u8(8)))) + { usize(scale(x)) + { down(n % usize(4)) % usize(9) } } } }
