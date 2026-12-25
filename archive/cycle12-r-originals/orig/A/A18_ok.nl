export(c) fn pick(nonnull table: span<read,u32>, index: usize) -> u32 {
    if (index < len(table)) { read(element(table, index)) } else { u32(0) }
}

fn inside() -> u32 {
    let t = Array<u32,3>{u32(4), u32(5), u32(6)};
    loan_read(t) { |r|
        let s = array_span(r);
        pick(s, usize(2))
    }
}
