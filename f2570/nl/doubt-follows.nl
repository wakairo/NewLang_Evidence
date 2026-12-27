// v1 は 0 か 1 なので、この腕には入らない。linear_follows の守りだけを外しても受理される。
fn f(m: usize, k: usize, c: bool, d: bool, b: u8) -> usize {
    let v0 = if (c) { usize(0) } else {
        let q = m / usize(2);
        if (m <= usize(1)) { q } else { return usize(0); }
    };
    let v1 = if (d) { let z = v0; z } else { usize(1) };
    let q0 = usize(b);
    let w = loan_read(q0) { |z| read(z) };
    if (usize(2) < v1) {
        if (k <= w) { usize(255) - k } else { usize(0) }
    } else { usize(0) }
}
fn main() -> unit { unit }
