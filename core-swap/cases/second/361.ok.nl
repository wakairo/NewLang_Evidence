fn resolve(shared: ref<write,Array<u8,4>>, name: u8) -> unit {
    store(element(array_span(shared), usize(0)), name)
}
fn same(head: span<read,u8>, name: u8) -> bool {
    if (usize(0) < len(head)) { read(element(head, usize(0))) == name } else { false }
}
fn is_current(shared: ref<write,Array<u8,4>>) -> bool {
    resolve(shared, u8(1));
    let head = array_span(shared);
    let copy = Array<u8,4>{read(element(head, usize(0))), read(element(head, usize(1))), read(element(head, usize(2))), read(element(head, usize(3)))};
    resolve(shared, u8(2));
    loan_read(copy) { |c| same(array_span(c), u8(1)) }
}
fn main() -> unit {
    let s = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    let r = loan_write(s) { |x| is_current(x) };
    unit
}
