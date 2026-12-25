fn resolve(shared: ref<write,Array<u8,4>>, name: u8) -> unit {
    store(element(array_span(shared), usize(0)), name)
}
fn same(head: span<read,u8>, name: u8) -> bool {
    if (usize(0) < len(head)) { read(element(head, usize(0))) == name } else { false }
}
fn resolve_name(shared: ref<write,Array<u8,4>>, name: u8) -> span<read,u8> {
    resolve(shared, name);
    array_span(shared)
}
fn is_current(shared: ref<write,Array<u8,4>>) -> bool {
    let head = resolve_name(shared, u8(1));
    resolve(shared, u8(2));
    same(head, u8(1))
}
fn main() -> unit {
    let s = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    let r = loan_write(s) { |x| is_current(x) };
    unit
}
