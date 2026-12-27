fn set(p: ref<write,usize>, v: usize) -> unit { store(p, v); unit }
fn main() -> unit {
    let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
    let i = usize(0);
    loan_write(i) { |p| set(p, usize(1)) };
    let w = loan_read(a) { |r| read(element(array_span(r), i)) };
    loan_write(i) { |p| set(p, usize(9)) };
    let v = loan_read(a) { |r| read(element(array_span(r), i)) };
    unit
}
