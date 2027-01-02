fn read_mark(p: ptr<u32>) -> u32 {
    loan_read_ptr(p) { |borrowed| read(borrowed) }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let p = { let former = u32(78); loan_read(former) { |borrowed| ptr_from_ref(borrowed) } };
    if (flag) {
        read_mark(p)
    } else {
        u32(11)
    }
}
