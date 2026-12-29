fn main() -> unit {
    let near = u8(41);
    let far = u8(199);
    let near_pointer = loan_read(near) { |view| ptr_from_ref(view) };
    let far_pointer = loan_read(far) { |view| ptr_from_ref(view) };
    let cursor = near_pointer;
    let displaced = loan_write(cursor) { |place|
        let captured = cursor;
        replace(place, captured)
    };
    let first = loan_read_ptr(displaced) { |view| read(view) };
    let second = loan_read_ptr(cursor) { |view| read(view) };
    assert(first == u8(41));
    assert(second == u8(199))
}
