fn main() -> unit {
    let x = usize(4);
    let old = loan_write(x) { |w|
        let before = read(w);
        store(w, before + usize(5));
        replace(w, usize(13))
    };
    let after = loan_read(x) { |r| read(r) };
    assert(old == usize(9));
    assert(after == usize(13));
    unit
}
