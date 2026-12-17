fn main() -> unit {
    let byte_cell = usize(33);
    let earlier = loan_write(byte_cell) { |slot|
        let alias = slot;
        let prior = replace(alias, usize(9));
        prior
    };
    let current = byte_cell;
    earlier;
    current;
    unit
}
