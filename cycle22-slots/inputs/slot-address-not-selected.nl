fn main() -> unit {
    let endpoint = u8(73);
    let token = loan_read(endpoint) { |view| ptr_from_ref(view) };
    let cursor = token;
    let moved = loan_write(cursor) { |place| ptr_from_ref(place) };
    let observed = u8(73);
    assert(observed == u8(73))
}
