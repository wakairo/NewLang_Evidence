// 51 local: ptr used after the local ended
fn main() -> unit {
    let p = { let x = u8(7); loan_read(x) { |r| ptr_from_ref(r) } };
    let y = loan_read_ptr(p) { |r| read(r) };
    unit
}
