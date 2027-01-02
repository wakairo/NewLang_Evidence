fn compare_reads(first: ptr<u32>, second: ptr<u32>) -> u32 {
    let x = loan_read_ptr(first) { |borrowed| read(borrowed) };
    let y = loan_read_ptr(second) { |borrowed| read(borrowed) };
    if (x == y) {
        u32(203)
    } else {
        u32(227)
    }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let west = u32(31);
        let east = u32(42);
        let first = loan_read(west) { |borrowed| ptr_from_ref(borrowed) };
        let other = loan_read(east) { |borrowed| ptr_from_ref(borrowed) };
        let second = if (flag) {
        other
    } else {
        first
    };
    compare_reads(first, second)
}
