fn main() -> unit {
    let a = Array<usize,3>{usize(2), usize(0), usize(1)};
    let b = Array<usize,2>{usize(0), usize(0)};
    loan_write(a) { |ar| loan_read(b) { |br|
        let e = array_span(ar);
        let y = array_span(br);
        let v = read(element(e, usize(0)));
        store(element(e, usize(0)), usize(1));
        if (v < len(y)) { let z = read(element(y, v)); unit } else { unit }
    } }
}
