fn main() -> unit {
    let x = usize(4);
    let store = usize(1);
    loan_write(x) { |w|
        store(w, usize(9))
    };
    let observed = loan_read(x) { |r|
        read(r)
    };
    assert(observed == usize(9));
    unit
}
