// 52 ptr of an element, lent again
fn main() -> unit {
    let a = [u8(1), u8(2), u8(3), u8(4)];
    let p = loan_read(a) { |r| let e = element(array_span(r), usize(2)); ptr_from_ref(e) };
    let y = loan_read_ptr(p) { |r| read(r) };
    unit
}
