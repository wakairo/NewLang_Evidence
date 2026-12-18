fn read_mode(input: ref<read,u8>) -> u8 {
    read(input)
}

fn main() -> unit {
    let mode = u8(38);
    let address = if (usize(1) < usize(2)) {
        loan_read(mode) { |r| ptr_from_ref(r) }
    } else {
        let token = loan_read(mode) { |r| ptr_from_ref(r) };
        token
    };
    let current = loan_read_ptr(address) { |r| read_mode(r) };
    assert(current == u8(38));
    unit
}
