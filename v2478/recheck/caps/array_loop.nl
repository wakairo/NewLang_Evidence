fn sum(n: usize) -> m32 {
    let a = Array<m32,4>{m32(1), m32(2), m32(3), m32(4)};
    loop (i = usize(0), t = m32(0)) {
        if (i < n) {
            if (i < usize(4)) {
                let v = loan_read(a) { |r| let s = array_span(r); read(element(s, i)) };
                continue(i + usize(1), t + v);
            } else { break t; }
        } else { break t; }
    }
}
fn main() -> unit { let x = sum(usize(3)); assert(x == m32(6)); unit }
