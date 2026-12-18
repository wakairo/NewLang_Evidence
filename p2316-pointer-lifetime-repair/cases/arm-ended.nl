fn read_mode(input: ref<read,u8>) -> u8 {
    read(input)
}

fn main() -> unit {
    let mode = u8(38);
    let token = if (usize(1) < usize(2)) {
        loan_read(mode) { |r| ptr_from_ref(r) }
    } else {
        let mode = u8(61);
        loan_read(mode) { |r| ptr_from_ref(r) }
    };
    let current = loan_read(mode) { |r| read_mode(r) };
    assert(current == u8(38));
    unit
}
