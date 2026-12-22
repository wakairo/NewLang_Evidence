fn main() -> unit {
    let seed = u8(5);
    let p0 = loan_read(seed) { |r| ptr_from_ref(r) };
    loop (i = usize(0), p = p0) { if (i < usize(3)) {
        loan_read_ptr(p) { |r| let v = read(r); unit };
        let x = u8(1);
        let px = loan_read(x) { |r| ptr_from_ref(r) };
        continue(i + usize(1), px);
    } else { break unit; } };
    unit
}
