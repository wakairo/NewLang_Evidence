fn f(b: usize) -> u8 {
    let q0 = b; let q1 = b;
    loop (i = usize(0)) {
        if (i < usize(2)) {
            let k = loan_read(q1) { |r| read(r) };
            loan_write(q0) { |w| store(w, k) };
            loan_write(q1) { |w| store(w, usize(5)) };
            continue(i + usize(1));
        } else { break unit; }
    };
    if (b < usize(4)) {
        let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) };
        let v = loan_read(q0) { |r| read(r) };
        loan_read(t) { |s| read(element(array_span(s), v)) }
    } else { u8(0) }
}
fn main() -> unit { let x = f(usize(3)); unit }
