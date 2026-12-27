// 50 local: ptr taken out, lent again while live (good)
fn main() -> unit {
    let x = u8(7);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let y = loan_read_ptr(p) { |r| read(r) };
    unit
}
