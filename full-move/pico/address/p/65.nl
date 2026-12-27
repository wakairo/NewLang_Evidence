// 65 ptr of an element of a local array
fn main() -> unit {
    let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
    let p = loan_read(a) { |r| let s = array_span(r); let e = element(s, usize(2)); ptr_from_ref(e) };
    let y = loan_read_ptr(p) { |r| read(r) };
    unit
}
