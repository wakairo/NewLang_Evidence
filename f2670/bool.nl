fn f(b: bool) -> u8 {
    let q0 = b; let q1 = b;
    loop (i = usize(0)) {
        if (i < usize(2)) {
            let k = loan_read(q1) { |r| read(r) };
            loan_write(q0) { |w| store(w, k) };
            loan_write(q1) { |w| store(w, false) };
            continue(i + usize(1));
        } else { break unit; }
    };
    if (b) {
        let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) };
        let v = loan_read(q0) { |r| read(r) };
        let j = if (v) { usize(3) } else { usize(5) };
        loan_read(t) { |s| read(element(array_span(s), j)) }
    } else { u8(0) }
}
fn main() -> unit { let x = f(true); unit }
