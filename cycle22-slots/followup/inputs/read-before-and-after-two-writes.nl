fn main() -> unit {
    let near = u8(41);
    let far = u8(199);
    let near_pointer = loan_read(near) { |view| ptr_from_ref(view) };
    let far_pointer = loan_read(far) { |view| ptr_from_ref(view) };
    let cursor = near_pointer;
    let displaced = loan_write(cursor) { |place|
        replace(place, far_pointer)
    };
    let first = loan_read_ptr(displaced) { |view| read(view) };
    let second = loan_read_ptr(cursor) { |view| read(view) };
    assert(first == u8(41));
    assert(second == u8(199));
    let middle = loan_write(cursor) { |place| replace(place, near_pointer) };
    let was_far = loan_read_ptr(middle) { |view| read(view) };
    let now_near = loan_read_ptr(cursor) { |view| read(view) };
    assert(was_far == u8(199));
    assert(now_near == u8(41))
}
