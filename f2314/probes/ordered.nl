fn choose_value(first: usize, later: usize) -> usize {
    if (first == usize(8)) { later } else { usize(99) }
}
fn main() -> unit {
    let cell = usize(4);
    let prior = loan_read(cell) { |r| read(r) };
    let returned = loan_write(cell) { |w|
        let alias = w;
        let displaced = replace(w, {
            store(alias, usize(8));
            usize(9)
        });
        choose_value(displaced, read(alias))
    };
    let current = loan_read(cell) { |r| let alias = r; read(alias) };
    assert(prior == usize(4));
    assert(returned == usize(9));
    assert(current == usize(9));
    unit
}
