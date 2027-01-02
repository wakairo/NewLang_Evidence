fn read_pigment(p: ptr<u32>) -> u32 {
    loan_read_ptr(p) { |borrowed| read(borrowed) }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let pigment = u32(57);
        let p = loan_read(pigment) { |borrowed| ptr_from_ref(borrowed) };
        let marker = if (flag) {
        Option<u32>::Some(u32(1))
    } else {
        Option<u32>::None
    };
    match marker {
        None => {
            u32(28)
        },
        Some(present) => {
            read_pigment(p)
        },
    }
}
