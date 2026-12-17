fn store_via(target: ref<write,usize>) -> unit {
    store(target, usize(0));
    unit
}
fn main() -> unit {
    let cell = usize(6);
    loan_write(cell) { |w| store_via(w) };
    let current = loan_read(cell) { |r| read(r) };
    assert(current == usize(0));
    unit
}
