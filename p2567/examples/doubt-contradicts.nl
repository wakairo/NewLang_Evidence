// v はいつも 0 なので、この腕には入らない。linear_contradicts の守りを外すと受理される。
fn f(m: usize, k: usize, c: bool, b: u8) -> usize {
    let v = if (c) { usize(0) } else {
        let q = m / usize(2);
        if (m <= usize(1)) { q } else { return usize(0); }
    };
    let q0 = usize(b);
    let w = loan_read(q0) { |z| read(z) };
    if (usize(1) <= v) {
        if (k <= w) { usize(255) - k } else { usize(0) }
    } else { usize(0) }
}
fn main() -> unit { unit }
