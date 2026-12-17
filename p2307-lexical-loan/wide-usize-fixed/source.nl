fn select(first: usize, second: usize) -> usize {
    if (first == usize(700)) { second } else { usize(1) }
}
fn main() -> unit {
    let storage = usize(700);
    let other = usize(65535);
    let returned = loan_write(storage) { |slot|
        select(replace(slot, usize(513)), replace(slot, usize(2048)))
    };
    let current = storage;
    returned;
    current;
    other;
    unit
}
