fn outer_read(p: ptr<u32>) -> u32 {
    middle_read(p)
}

fn middle_read(p: ptr<u32>) -> u32 {
    actual_read(p)
}

fn actual_read(p: ptr<u32>) -> u32 {
    loan_read_ptr(p) { |borrowed| read(borrowed) }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let sample = if (flag) {
        u32(83)
    } else {
        u32(19)
    };
    let p = loan_read(sample) { |borrowed| ptr_from_ref(borrowed) };
    outer_read(p)
}
