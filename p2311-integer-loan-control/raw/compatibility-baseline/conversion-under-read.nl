fn main() -> unit {
    let octet = u8(1);
    let amount = usize(42);
    assert(amount <= usize(255));
    let observed = loan_read(octet) { |scope| u8(amount) };
    observed;
    unit
}
