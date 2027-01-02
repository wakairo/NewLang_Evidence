export(c) fn r_observe(flag: bool) -> u32 {
    let sample = if (flag) {
        u32(83)
    } else {
        u32(19)
    };
    let p = loan_read(sample) { |borrowed| ptr_from_ref(borrowed) };
    loan_read_ptr(p) { |borrowed| read(borrowed) }
}
