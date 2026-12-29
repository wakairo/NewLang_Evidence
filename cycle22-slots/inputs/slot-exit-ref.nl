fn main() -> unit {
    let endpoint = u8(73);
    let token = loan_read(endpoint) { |view| ptr_from_ref(view) };
    let cursor = token;
    let moved = loan_write(cursor) { |place| place };
    let pointer = read(moved);
    let observed = loan_read_ptr(pointer) { |view| read(view) };
    assert(observed == u8(73))
}
