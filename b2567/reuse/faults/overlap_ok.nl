fn both(p: ref<write,usize>, q: ref<write,usize>) -> u8 {
    let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
    store(q, usize(0));
    store(p, usize(9));
    let k = read(q);
    loan_read(a) { |r| read(element(array_span(r), k)) }
}
fn main() -> unit {
    let x = usize(0); let y = usize(1);
    let s = loan_write(x) { |p| loan_write(y) { |q| both(p, q) } };
    let i = usize(0); let z = usize(1);
    let t = loan_write(i) { |p| loan_write(z) { |q| both(p, q) } };
    unit
}
