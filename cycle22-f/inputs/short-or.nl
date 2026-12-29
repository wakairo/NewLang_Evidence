fn write_mark(out: ref<write,u8>) -> bool {
    store(out, u8(67));
    true
}
fn through(out: ref<write,u8>) -> bool { write_mark(out) }
export(c) fn observed(flag: bool) -> u8 {
    let mark = u8(19);
    let selected = loan_write(mark) { |r| flag || through(r) };
    if (selected) { mark } else { u8(0) }
}
