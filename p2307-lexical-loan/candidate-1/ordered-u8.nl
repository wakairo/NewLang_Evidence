fn select(first: u8, second: u8) -> u8 {
    if (first == u8(49)) { second } else { u8(1) }
}
fn main() -> unit {
    let storage = u8(49);
    let other = u8(81);
    let returned = loan_write(storage) { |slot|
        select(replace(slot, u8(7)), replace(slot, u8(20)))
    };
    let current = storage;
    returned;
    current;
    other;
    unit
}
