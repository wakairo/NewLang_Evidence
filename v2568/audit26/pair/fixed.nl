export(c) fn lookup(seed: u8, selector: u8) -> u32 {
    let values = Array<u8,4>{seed, u8(11), u8(29), u8(47)};
    let index = usize(selector);
    if (index < usize(3)) {
        loan_read(values) { |view|
            let window = array_span(view);
            u32(read(element(window, index)))
        }
    } else {
        u32(256)
    }
}
