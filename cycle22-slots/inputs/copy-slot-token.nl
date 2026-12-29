fn main() -> unit {
    let endpoint = u8(73);
    let token = loan_read(endpoint) { |view| ptr_from_ref(view) };
    let cursor = token;
    let moved = loan_write(cursor) { |place| read(place) };
    let observed = loan_read_ptr(moved) { |view| read(view) };
    assert(observed == u8(73))
}
