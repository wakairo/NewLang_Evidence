fn main() -> unit { unit }
fn f(b: usize) -> u8 {
    let q0 = b; let q1 = b;
    loop (i = u8(0)) {
        if (i >= u8(2)) { break unit; } else { unit };
        let k = loan_read(q1) { |r| read(r) };
        loan_write(q0) { |w| store(w, k) };
        loan_write(q1) { |w| store(w, usize(200)) };
        continue(i + u8(1));
    };
    if (b < usize(4)) {
        let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) };
        let v = loan_read(q0) { |r| read(r) };
        loan_read(t) { |s| read(element(array_span(s), v)) }
    } else { u8(0) }
}
export(c) fn go(c: bool, d: bool) -> u8 { f(usize(3)) }
