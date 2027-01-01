fn main() -> unit { unit }
fn f(a: usize, b: usize, x: usize, y: usize) -> u8 {
    if (a <= b) {
        let p0 = a; let p1 = a; let p2 = x;
        let q0 = b; let q1 = b; let q2 = y;
        loop (i = u8(0)) {
            if (i >= u8(2)) { break unit; } else { unit };
            let g0 = loan_read(p1) { |r| read(r) }; loan_write(p0) { |w| store(w, g0) };
            let k0 = loan_read(q1) { |r| read(r) }; loan_write(q0) { |w| store(w, k0) };
            let g1 = loan_read(p2) { |r| read(r) }; loan_write(p1) { |w| store(w, g1) };
            let k1 = loan_read(q2) { |r| read(r) }; loan_write(q1) { |w| store(w, k1) };
            continue(i + u8(1));
        };
        let u = loan_read(p0) { |r| read(r) };
        let v = loan_read(q0) { |r| read(r) };
        if (v < usize(4)) {
            let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) };
            loan_read(t) { |s| read(element(array_span(s), v - u)) }
        } else { u8(0) }
    } else { u8(0) }
}
export(c) fn go(c: bool, d: bool) -> u8 { f(usize(1), usize(2), usize(3), usize(1)) }
