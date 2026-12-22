fn main() -> unit {
    loop (i = usize(0)) { if (i < usize(3)) {
        let x = u8(1);
        let px = loan_read(x) { |r| ptr_from_ref(r) };
        loan_read_ptr(px) { |r| let v = read(r); assert(v == u8(1)); unit };
        continue(i + usize(1));
    } else { break unit; } };
    unit
}
